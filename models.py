import random
import string
from datetime import datetime


class Question:
    """One question. It can be typed or multiple choice."""

    def __init__(self, text, answer, choices=None):
        self.text = text
        self.answer = answer
        self.choices = choices or []

    def is_multiple_choice(self):
        return bool(self.choices)

    def option_lines(self):
        """Return lines like 'A) int' for multiple-choice questions."""
        return [f"{string.ascii_uppercase[i]}) {choice}"
                for i, choice in enumerate(self.choices)]

    def check(self, answer):
        """Return True if the answer is correct (letter or text)."""
        given = answer.strip().lower()
        if self.choices and len(given) == 1:
            index = string.ascii_lowercase.find(given)
            if 0 <= index < len(self.choices):
                given = self.choices[index].strip().lower()
        return given == self.answer.strip().lower()


class Deck:
    """A named group of questions."""

    def __init__(self, name, questions):
        self.name = name
        self.questions = questions

    @classmethod
    def from_dict(cls, data):
        """Build a deck from one entry of decks.json."""
        questions = [
            Question(item["text"], item["answer"], item.get("choices"))
            for item in data["questions"]
        ]
        return cls(data["name"], questions)


class QuizSession:
    """Runs one round of a deck and returns the result."""

    def __init__(self, deck, questions=None):
        self.deck = deck
        self.questions = list(deck.questions if questions is None else questions)
        self.wrong_questions = []

    def run(self, ask=input, show=print):
        """Ask every question once. Return a result dictionary."""
        random.shuffle(self.questions)
        score = 0
        for number, question in enumerate(self.questions, start=1):
            show(f"\nQ{number}. {question.text}")
            for line in question.option_lines():
                show(f"   {line}")
            if question.check(ask("Your answer: ")):
                show("Correct!")
                score += 1
            else:
                show(f"Wrong. Correct answer: {question.answer}")
                self.wrong_questions.append(question)

        return {
            "deck": self.deck.name,
            "score": score,
            "total": len(self.questions),
            "date": datetime.now().isoformat(),
            "wrong": [question.text for question in self.wrong_questions],
        }
