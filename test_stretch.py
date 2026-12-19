import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import storage
from models import Deck, Question, QuizSession


class PractiseMistakesTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / "progress.json"
        self.deck = Deck("Demo", [Question("Q1", "a"), Question("Q2", "b"), Question("Q3", "c")])

    def tearDown(self):
        self.folder.cleanup()

    def play(self, answers, questions=None):
        replies = iter(answers)
        with patch("random.shuffle"):
            return QuizSession(self.deck, questions).run(
                ask=lambda prompt: next(replies), show=lambda text: None)

    def test_result_lists_missed_questions(self):
        result = self.play(["a", "x", "y"])
        self.assertEqual(result["wrong"], ["Q2", "Q3"])

    def test_last_round_decides_what_was_missed(self):
        storage.save_result("Ana", self.play(["x", "x", "x"]), self.path)
        storage.save_result("Ana", self.play(["a", "b", "x"]), self.path)
        self.assertEqual(storage.get_last_wrong("Ana", "Demo", self.path), ["Q3"])

    def test_nothing_to_practise_when_all_correct_or_unplayed(self):
        storage.save_result("Ana", self.play(["a", "b", "c"]), self.path)
        self.assertEqual(storage.get_last_wrong("Ana", "Demo", self.path), [])
        self.assertEqual(storage.get_last_wrong("Ana", "Other", self.path), [])
        self.assertEqual(storage.get_last_wrong("Ben", "Demo", self.path), [])

    def test_old_results_without_wrong_list_still_work(self):
        old = {"deck": "Demo", "score": 1, "total": 3, "date": "x"}
        storage.save_result("Ana", old, self.path)
        self.assertEqual(storage.get_last_wrong("Ana", "Demo", self.path), [])

    def test_session_can_ask_only_chosen_questions(self):
        result = self.play(["b"], questions=[self.deck.questions[1]])
        self.assertEqual((result["score"], result["total"]), (1, 1))


if __name__ == "__main__":
    unittest.main()
