"""Fetch quiz questions from the Open Trivia Database."""
import html
import random

import requests

from models import Question

API_URL = "https://opentdb.com/api.php"
TIMEOUT = 10
ERROR_MESSAGES = {
    1: "Not enough questions for that choice. Try a smaller number.",
    2: "The request had an invalid setting.",
    5: "Too many requests. Wait 5 seconds and try again.",
}


class APIError(Exception):
    """Online questions could not be loaded."""


def to_question(item):
    """Turn one API result into a decoded Question with shuffled choices."""
    answer = html.unescape(item["correct_answer"])
    choices = [answer] + [html.unescape(c) for c in item["incorrect_answers"]]
    random.shuffle(choices)
    return Question(html.unescape(item["question"]), answer, choices)


def fetch_questions(amount, difficulty=None):
    """Return a list of Question objects, or raise APIError."""
    params = {"amount": amount, "type": "multiple"}
    if difficulty:
        params["difficulty"] = difficulty
    try:
        response = requests.get(API_URL, params=params, timeout=TIMEOUT)
        if response.status_code == 429:
            raise APIError(ERROR_MESSAGES[5])
        response.raise_for_status()
        data = response.json()
        code = data["response_code"]
        if code != 0:
            raise APIError(ERROR_MESSAGES.get(code, f"API error code {code}."))
        questions = [to_question(item) for item in data["results"]]
    except requests.Timeout:
        raise APIError("The quiz server took too long to answer.")
    except requests.ConnectionError:
        raise APIError("Could not connect. Check your internet connection.")
    except (ValueError, KeyError, TypeError):
        raise APIError("The quiz server sent a bad response.")
    except requests.RequestException:
        raise APIError("The quiz server returned an error.")
    if not questions:
        raise APIError("The quiz server sent no questions.")
    return questions