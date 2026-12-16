import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import quiz

SAMPLE = [{"question": f"Q{i}", "answer": "Paris"} for i in range(10)]


def run(func, *args, inputs=()):
    """Run func with fake keyboard input. Return (result, printed text)."""
    output = io.StringIO()
    with patch("builtins.input", side_effect=list(inputs)), redirect_stdout(output):
        result = func(*args)
    return result, output.getvalue()


class QuizTests(unittest.TestCase):
    def test_question_file_has_at_least_10(self):
        questions, _ = run(quiz.load_questions, quiz.QUESTIONS_FILE)
        self.assertGreaterEqual(len(questions), 10)

    def test_bad_and_blank_lines_are_skipped(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "q.txt"
            path.write_text("A?|a\n\nno separator\n|x\ny|\na|b|c\n", encoding="utf-8")
            questions, output = run(quiz.load_questions, path)
        self.assertEqual(questions, [{"question": "A?", "answer": "a"}])
        self.assertEqual(output.count("Warning"), 4)

    def test_case_and_spaces_are_ignored(self):
        for reply in ("Paris", "paris", "  PARIS  "):
            result, _ = run(quiz.ask_question, SAMPLE[0], inputs=[reply])
            self.assertTrue(result)

    def test_wrong_answer(self):
        result, _ = run(quiz.ask_question, SAMPLE[0], inputs=["London"])
        self.assertFalse(result)

    def test_invalid_counts_are_rejected(self):
        result, _ = run(quiz.ask_how_many, 10, inputs=["abc", "0", "11", "4"])
        self.assertEqual(result, 4)

    def test_score_percentage_and_review(self):
        with patch("random.shuffle"):
            _, output = run(quiz.play_round, SAMPLE, inputs=["4", "paris", "paris", "paris", "x"])
        self.assertIn("Score: 3/4 (75.0%)", output)
        self.assertIn("Q3", output.split("Review your wrong answers:")[1])
        self.assertIn("Correct answer: Paris", output)

    def test_questions_are_shuffled(self):
        with patch("random.shuffle") as shuffle:
            run(quiz.play_round, SAMPLE, inputs=["1", "paris"])
        shuffle.assert_called_once()

    def test_play_again(self):
        self.assertTrue(run(quiz.play_again, inputs=["maybe", "y"])[0])
        self.assertFalse(run(quiz.play_again, inputs=["n"])[0])


if __name__ == "__main__":
    unittest.main()
