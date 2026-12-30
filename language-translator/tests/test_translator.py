"""Tests for translator.py logic (no network needed).

I use a fake translator so the tests check my chunking and error
handling, not Google's server. The real translation quality depends
on Google Translate itself.

Run from the language-translator folder:
    python -m unittest discover tests
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from translator import (  # noqa: E402
    TranslationError,
    detect_language,
    split_into_chunks,
    translate_text,
)


class FakeTranslator:
    """Pretends to translate by uppercasing and tagging the text."""

    def __init__(self, source, target):
        self.source = source
        self.target = target

    def translate(self, text):
        return f"[{self.source}->{self.target}] {text.upper()}"


def fake_factory(source, target):
    return FakeTranslator(source, target)


class TestSplitIntoChunks(unittest.TestCase):
    def test_short_text_stays_one_chunk(self):
        self.assertEqual(split_into_chunks("Hello world."), ["Hello world."])

    def test_long_text_is_split_under_limit(self):
        text = " ".join(["This is a test sentence."] * 400)
        chunks = split_into_chunks(text, max_chars=500)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(c) <= 500 for c in chunks))

    def test_no_words_lost_in_chunking(self):
        text = " ".join([f"Sentence number {i}." for i in range(200)])
        rejoined = " ".join(split_into_chunks(text, max_chars=300))
        self.assertEqual(rejoined.split(), text.split())


class TestTranslateText(unittest.TestCase):
    def test_basic_translation_uses_language_codes(self):
        result = translate_text("hello", "English", "Nepali",
                                translator_factory=fake_factory)
        self.assertEqual(result, "[en->ne] HELLO")

    def test_empty_text_raises_friendly_error(self):
        with self.assertRaises(TranslationError):
            translate_text("   ", "English", "Nepali",
                           translator_factory=fake_factory)

    def test_same_language_raises_friendly_error(self):
        with self.assertRaises(TranslationError):
            translate_text("hello", "English", "English",
                           translator_factory=fake_factory)

    def test_rate_limit_becomes_friendly_error(self):
        class TooManyRequests(Exception):
            pass

        class FailingTranslator:
            def translate(self, text):
                raise TooManyRequests("slow down")

        with self.assertRaises(TranslationError) as ctx:
            translate_text("hello", "English", "Nepali",
                           translator_factory=lambda s, t: FailingTranslator())
        self.assertIn("rate-limiting", str(ctx.exception))


class TestDetectLanguage(unittest.TestCase):
    def test_detects_english(self):
        self.assertEqual(
            detect_language("Hello, how are you today? I am learning Python."),
            "English",
        )

    def test_detects_nepali(self):
        self.assertEqual(
            detect_language("नमस्ते, तपाईं कस्तो हुनुहुन्छ? म नेपालबाट हुँ।"),
            "Nepali",
        )


if __name__ == "__main__":
    unittest.main()
