import tempfile
import unittest
from pathlib import Path
from unittest import mock

import requests

import api
import storage
from models import Deck

ITEM = {
    "question": "Who wrote &quot;Hamlet&quot;?",
    "correct_answer": "Shakespeare",
    "incorrect_answers": ["Dickens", "Austen", "Orwell"],
}


def fake_reply(data):
    reply = mock.Mock(status_code=200)
    reply.json.return_value = data
    return reply


class ApiTests(unittest.TestCase):
    def test_question_is_decoded_with_all_choices(self):
        question = api.to_question(ITEM)
        self.assertEqual(question.text, 'Who wrote "Hamlet"?')
        self.assertEqual(
            sorted(question.choices),
            ["Austen", "Dickens", "Orwell", "Shakespeare"],
        )
        self.assertTrue(question.check("shakespeare"))

    def test_request_uses_params_and_timeout(self):
        reply = fake_reply({"response_code": 0, "results": [ITEM]})
        with mock.patch("api.requests.get", return_value=reply) as get:
            api.fetch_questions(5, "easy")
        get.assert_called_once_with(
            api.API_URL,
            params={"amount": 5, "type": "multiple", "difficulty": "easy"},
            timeout=api.TIMEOUT,
        )

    def test_network_problems_raise_api_error(self):
        for problem in (requests.Timeout, requests.ConnectionError):
            with self.subTest(problem=problem):
                with mock.patch("api.requests.get", side_effect=problem):
                    with self.assertRaises(api.APIError):
                        api.fetch_questions(5)

    def test_bad_replies_raise_api_error(self):
        for data in ({"response_code": 1, "results": []}, {"oops": True}):
            with self.subTest(data=data):
                with mock.patch("api.requests.get",
                                return_value=fake_reply(data)):
                    with self.assertRaises(api.APIError):
                        api.fetch_questions(5)


class SaveDeckTests(unittest.TestCase):
    def test_saved_deck_can_be_loaded_again(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "decks.json"
            path.write_text('{"decks": []}', encoding="utf-8")
            storage.add_deck(Deck("Online", [api.to_question(ITEM)]), path)
            deck = storage.load_decks(path)[0]
        self.assertEqual(deck.name, "Online")
        self.assertEqual(deck.questions[0].answer, "Shakespeare")
        self.assertEqual(len(deck.questions[0].choices), 4)


if __name__ == "__main__":
    unittest.main()