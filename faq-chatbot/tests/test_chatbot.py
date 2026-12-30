"""Basic tests for the FAQ chatbot matching logic.

Run from the faq-chatbot folder:
    python -m unittest discover tests
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from chatbot import FaqChatbot, preprocess  # noqa: E402


class TestPreprocess(unittest.TestCase):
    def test_lowercase_and_punctuation(self):
        self.assertEqual(preprocess("How much does it COST?!"),
                         ["how", "much", "price"])

    def test_synonym_mapping(self):
        self.assertIn("price", preprocess("what is the charge"))

    def test_stop_words_removed(self):
        self.assertNotIn("the", preprocess("the card is here"))


class TestChatbot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bot = FaqChatbot()

    def test_price_question(self):
        result = self.bot.ask("What is the price?")
        self.assertEqual(result["matched_question"],
                         "How much does TapToLink cost?")

    def test_paraphrased_question(self):
        result = self.bot.ask("Can I pay using eSewa or Khalti?")
        self.assertEqual(result["matched_question"], "How do I pay?")

    def test_unknown_question_says_dont_know(self):
        result = self.bot.ask("What is the weather in Pokhara tomorrow?")
        self.assertIsNone(result["matched_question"])

    def test_empty_question(self):
        result = self.bot.ask("   ")
        self.assertIsNone(result["matched_question"])
        self.assertEqual(result["confidence"], 0.0)


if __name__ == "__main__":
    unittest.main()
