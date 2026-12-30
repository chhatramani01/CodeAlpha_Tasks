"""
Translation logic for the Language Translator app.

CodeAlpha AI internship - Task 1 (Language Translation Tool)
Chhatramani Yadav

In my first version all of this lived inside app.py together with the
Streamlit UI. I moved it into its own file during the update so I can
unit-test the logic (chunking, language detection, error handling)
without opening the web app, and so the UI file stays readable.

Translation itself is done by Google Translate through the
deep_translator library. Note: this uses Google's free web endpoint,
not the paid Google Cloud Translation API, so it needs internet and
Google can rate-limit it if too many requests come from one IP. That
actually happened to me while testing, which is why translate_text()
below returns a friendly error message instead of crashing.
"""

import io
import re

from deep_translator import GoogleTranslator

# Languages I kept in the app. I am from Nepal, so Nepali, Hindi,
# Maithili and Bhojpuri had to be there - most translator demos only
# show European languages.
LANGUAGES = {
    "Auto Detect": "auto",
    "English": "en",
    "Nepali": "ne",
    "Hindi": "hi",
    "Maithili": "mai",
    "Bhojpuri": "bho",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Chinese (Simplified)": "zh-CN",
    "Japanese": "ja",
    "Arabic": "ar",
    "Russian": "ru",
    "Portuguese": "pt",
    "Italian": "it",
    "Korean": "ko",
}

# reverse lookup, code -> name, for showing the detected language
CODE_TO_NAME = {code: name for name, code in LANGUAGES.items() if code != "auto"}

# The free Google endpoint rejects very long text in one request
# (around 5000 characters). I split long input into chunks below this.
MAX_CHUNK_CHARS = 4500


class TranslationError(Exception):
    """Raised with a message that is safe to show to the user."""


def split_into_chunks(text, max_chars=MAX_CHUNK_CHARS):
    """Split long text into chunks, preferably at sentence endings.

    Splitting in the middle of a sentence gives worse translation,
    so I first split into sentences and pack them into chunks. A
    single sentence longer than the limit is hard-split as a last
    resort.
    """
    if len(text) <= max_chars:
        return [text]

    sentences = re.split(r"(?<=[.!?।])\s+", text)
    chunks, current = [], ""
    for sentence in sentences:
        while len(sentence) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            chunks.append(sentence[:max_chars])
            sentence = sentence[max_chars:]
        if len(current) + len(sentence) + 1 > max_chars:
            chunks.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        chunks.append(current)
    return chunks


def detect_language(text):
    """Guess the language of the text, return its name or None.

    Uses langdetect, which runs locally (no API call). It is decent
    for longer sentences but can guess wrong on 2-3 word inputs, so
    the UI shows it as "detected" and the user can always override
    by selecting the source language manually.
    """
    try:
        from langdetect import DetectorFactory, detect

        DetectorFactory.seed = 0  # same input -> same result
        code = detect(text)
    except Exception:
        return None
    return CODE_TO_NAME.get(code)


def translate_text(text, source_name, target_name, translator_factory=None):
    """Translate text between two language names from LANGUAGES.

    translator_factory is only there for tests, so I can pass a fake
    translator and test chunking without calling Google every time.
    Returns the translated string, raises TranslationError with a
    user-friendly message on failure.
    """
    text = (text or "").strip()
    if not text:
        raise TranslationError("Please enter some text to translate first.")

    source_code = LANGUAGES[source_name]
    target_code = LANGUAGES[target_name]
    if source_code == target_code:
        raise TranslationError(
            "Source and target language are the same. "
            "Please choose a different target language."
        )

    factory = translator_factory or (
        lambda src, tgt: GoogleTranslator(source=src, target=tgt)
    )
    translator = factory(source_code, target_code)

    try:
        parts = [translator.translate(chunk)
                 for chunk in split_into_chunks(text)]
    except Exception as exc:
        # deep_translator raises its own exceptions; the most common
        # one I hit is TooManyRequests from Google's free endpoint.
        if "TooManyRequests" in type(exc).__name__ or "429" in str(exc):
            raise TranslationError(
                "Google Translate is rate-limiting requests right now. "
                "Please wait a minute and try again."
            ) from exc
        raise TranslationError(
            "Translation failed. Please check your internet connection "
            "and try again."
        ) from exc

    return " ".join(part for part in parts if part)


def text_to_speech(text, language_name):
    """Return MP3 audio bytes for the text, or None if unsupported.

    Uses gTTS (Google Text-to-Speech). It does not support Maithili
    and Bhojpuri, so for those languages the UI simply hides the
    listen button instead of failing.
    """
    code = LANGUAGES[language_name]
    try:
        from gtts import gTTS, lang

        if code not in lang.tts_langs():
            return None
        buffer = io.BytesIO()
        gTTS(text=text, lang=code).write_to_fp(buffer)
        return buffer.getvalue()
    except Exception:
        return None
