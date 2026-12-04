import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import project


ROOT = Path(__file__).resolve().parent
CARDS = [
    {"english": "friend", "german": "Freund", "emoji": "🤝"},
    {"english": "apple", "german": "Apfel", "emoji": "🍎"},
    {"english": "book", "german": "Buch", "emoji": "📖"},
]


class TerminalRoundTests(unittest.TestCase):
    def play(self, answers, *, terminal=True, offer_retry=True):
        output = io.StringIO()
        with (
            patch("project.choose_words", return_value=CARDS),
            patch("project.sys.stdin.isatty", return_value=terminal),
            contextlib.redirect_stdout(output),
            patch.object(output, "isatty", return_value=terminal),
            patch("project.paint", side_effect=lambda text, _: text),
            patch("builtins.input", side_effect=answers) as prompt,
        ):
            self.assertEqual(project.run_challenge(3, offer_retry=offer_retry), 0)
        return output.getvalue(), [call.args[0] for call in prompt.call_args_list]

    def test_exact_answer_is_normalized_and_wrong_answer_is_rejected(self):
        self.assertTrue(project.verify_translation(" freund ", "Freund"))
        self.assertFalse(project.verify_translation("wrong", "Freund"))

    def test_round_deals_unique_cards(self):
        with patch("project.vocab", CARDS):
            words = project.choose_words(2)
        self.assertEqual(len(words), 2)
        self.assertEqual(len({word["english"] for word in words}), 2)
        self.assertTrue(all(word in CARDS for word in words))

    def test_retry_repeats_only_missed_cards_and_keeps_scores_separate(self):
        output, prompts = self.play(["Freund", "wrong", "Buch", "y", "Apfel"])
        self.assertIn("Round 02/03  apple", output)
        self.assertIn("Correct answer: Apfel", output)
        self.assertIn("Round 03/03  book", output)
        self.assertIn("Retry 01/01  apple", output)
        self.assertEqual(prompts[3], "Retry 1 missed card? [y/N] ")
        self.assertEqual(prompts.count("  German › "), 4)
        self.assertIn("Result: 2 out of 3 correct.", output)
        self.assertIn("Result: 1 out of 1 correct.", output)

    def test_retry_does_not_repeat_recursively(self):
        output, prompts = self.play(["Freund", "wrong", "Buch", "yes", "wrong"])
        self.assertEqual(len(prompts), 5)
        self.assertIn("RETRY RESULTS", output)
        self.assertIn("Result: 0 out of 1 correct.", output)

    def test_declined_retry_does_not_open_another_round(self):
        output, prompts = self.play(["Freund", "wrong", "Buch", ""])
        self.assertEqual(len(prompts), 4)
        self.assertNotIn("RETRY RESULTS", output)

    def test_piped_input_opt_out_and_perfect_round_skip_offer(self):
        for terminal, offer_retry, answers in [
            (False, True, ["Freund", "wrong", "Buch"]),
            (True, False, ["Freund", "wrong", "Buch"]),
            (True, True, ["Freund", "Apfel", "Buch"]),
        ]:
            with self.subTest(terminal=terminal, offer_retry=offer_retry, answers=answers):
                _, prompts = self.play(answers, terminal=terminal, offer_retry=offer_retry)
                self.assertEqual(prompts, ["  German › "] * 3)

    def test_empty_deck_exits_without_prompt(self):
        with (
            patch("project.vocab", []),
            patch("builtins.input") as prompt,
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            self.assertEqual(project.run_challenge(3), 1)
        prompt.assert_not_called()

    def test_cli_finds_its_deck_if_launched_from_another_directory(self):
        with tempfile.TemporaryDirectory() as cwd:
            result = subprocess.run(
                [sys.executable, str(ROOT / "project.py"), "vocab"],
                cwd=cwd, text=True, capture_output=True, check=True,
            )
        self.assertIn("apple", result.stdout)

    def test_cli_rejects_non_positive_count(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "project.py"), "challenge", "--num", "0"],
            text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("positive whole number", result.stderr)

    def test_cli_eof_is_clean(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "project.py"), "challenge", "--num", "2"],
            input="", text=True, capture_output=True, check=True,
        )
        self.assertIn("Round ended.", result.stdout)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
