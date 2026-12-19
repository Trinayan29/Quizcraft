import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import storage
from models import Deck, Question, QuizSession


class QuestionTests(unittest.TestCase):
    def setUp(self):
        self.typed = Question("Keyword for functions?", "def")
        self.choice = Question("Type of True?", "bool", ["int", "str", "bool", "float"])

    def test_typed_answer_ignores_case_and_spaces(self):
        self.assertTrue(self.typed.check("  DEF "))
        self.assertFalse(self.typed.check("class"))

    def test_multiple_choice_accepts_letter(self):
        self.assertTrue(self.choice.check("c"))
        self.assertTrue(self.choice.check(" C "))
        self.assertFalse(self.choice.check("a"))
        self.assertFalse(self.choice.check("z"))

    def test_multiple_choice_accepts_option_text(self):
        self.assertTrue(self.choice.check("BOOL"))

    def test_options_are_labelled(self):
        self.assertEqual(self.choice.option_lines(),
                         ["A) int", "B) str", "C) bool", "D) float"])
        self.assertEqual(self.typed.option_lines(), [])


class DeckTests(unittest.TestCase):
    def test_deck_built_from_json_data(self):
        data = {"name": "Demo", "questions": [
            {"text": "Q1", "answer": "a"},
            {"text": "Q2", "answer": "b", "choices": ["a", "b"]},
        ]}
        deck = Deck.from_dict(data)
        self.assertEqual(deck.name, "Demo")
        self.assertEqual(len(deck.questions), 2)
        self.assertFalse(deck.questions[0].is_multiple_choice())
        self.assertTrue(deck.questions[1].is_multiple_choice())

    def test_decks_json_is_valid(self):
        decks = storage.load_decks()
        self.assertGreaterEqual(len(decks), 2)
        for deck in decks:
            self.assertTrue(deck.questions)
            for question in deck.questions:
                if question.choices:
                    self.assertIn(question.answer, question.choices)


class QuizSessionTests(unittest.TestCase):
    def test_result_has_deck_score_total_and_date(self):
        deck = Deck("Demo", [Question("Q1", "a"), Question("Q2", "b"), Question("Q3", "c")])
        replies = {"Q1": "a", "Q2": "wrong", "Q3": "C"}
        session = QuizSession(deck)
        current = {}

        def show(text):
            if text.startswith("\nQ"):
                current["q"] = text.split(". ", 1)[1]

        with patch("random.shuffle"):
            result = session.run(ask=lambda prompt: replies[current["q"]], show=show)
        self.assertEqual(result["deck"], "Demo")
        self.assertEqual(result["score"], 2)
        self.assertEqual(result["total"], 3)
        datetime.fromisoformat(result["date"])
        self.assertEqual([q.text for q in session.wrong_questions], ["Q2"])


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / "progress.json"

    def tearDown(self):
        self.folder.cleanup()

    def result(self, deck, score, total):
        return {"deck": deck, "score": score, "total": total, "date": "x"}

    def test_missing_file_means_no_progress(self):
        self.assertEqual(storage.load_progress(self.path), {})
        self.assertEqual(storage.get_stats("anyone", self.path), {})

    def test_missing_file_is_created_automatically(self):
        self.assertFalse(self.path.exists())
        storage.ensure_progress_file(self.path)
        self.assertTrue(self.path.exists())
        self.assertEqual(json.loads(self.path.read_text()), {})

    def test_saving_creates_file_if_missing(self):
        storage.save_result("Ana", self.result("A", 1, 2), self.path)
        self.assertTrue(self.path.exists())

    def test_stats_survive_reopening(self):
        storage.save_result("Ana", self.result("A", 3, 5), self.path)
        storage.save_result("Ana", self.result("A", 5, 5), self.path)
        storage.save_result("Ana", self.result("A", 2, 5), self.path)
        stats = storage.get_stats("Ana", self.path)  # reads from disk again
        self.assertEqual(stats["A"], {"attempts": 3, "best_score": 5, "total": 5})

    def test_two_players_keep_separate_stats(self):
        storage.save_result("Ana", self.result("A", 4, 5), self.path)
        storage.save_result("Ben", self.result("B", 1, 2), self.path)
        self.assertEqual(list(storage.get_stats("Ana", self.path)), ["A"])
        self.assertEqual(list(storage.get_stats("Ben", self.path)), ["B"])
        self.assertEqual(storage.get_stats("Cara", self.path), {})

    def test_name_ignores_case_and_spaces(self):
        storage.save_result("Ana", self.result("A", 1, 2), self.path)
        storage.save_result("  ana ", self.result("A", 2, 2), self.path)
        self.assertEqual(storage.get_stats("ANA", self.path)["A"]["attempts"], 2)

    def test_best_score_uses_percentage(self):
        storage.save_result("Ana", self.result("A", 9, 12), self.path)  # 75%
        storage.save_result("Ana", self.result("A", 3, 5), self.path)   # 60%
        self.assertEqual(storage.get_stats("Ana", self.path)["A"]["best_score"], 9)
        storage.save_result("Ana", self.result("A", 4, 5), self.path)   # 80%
        best = storage.get_stats("Ana", self.path)["A"]
        self.assertEqual((best["best_score"], best["total"]), (4, 5))


if __name__ == "__main__":
    unittest.main()
