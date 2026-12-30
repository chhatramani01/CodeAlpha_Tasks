# 🌍 Language Translator

**CodeAlpha Artificial Intelligence Internship · Task 1 (Language Translation Tool)**
**By Chhatramani Yadav**

## What I built

![Language Translator demo](screenshots/demo.svg)

*Demo: translating English text to Nepali with Auto Detect source.*

A web app where you type text, choose the source and target language, and get the translation instantly. It supports **15 languages** — English, **Nepali, Hindi, Maithili, Bhojpuri**, Spanish, French, German, Chinese (Simplified), Japanese, Arabic, Russian, Portuguese, Italian and Korean — with auto-detection of the source language, a swap button, a copy button, text-to-speech for the translation, and a short history of your recent translations.

I deliberately included Maithili and Bhojpuri along with Nepali and Hindi. I am from Nepal and these languages are spoken around me every day, but most translator demo projects only show European languages.

## How it works

- **UI — `app.py` (Streamlit):** Streamlit turns the Python script into a web app. Language dropdowns, text areas and buttons are Streamlit widgets; a little custom CSS keeps the clean look from my first version. Because Streamlit reruns the whole script on every click, the chosen languages, texts and history are kept in `st.session_state`.
- **Translation logic — `translator.py`:** the actual work is separated from the UI so I can test it without a browser. Translation is done by **Google Translate** through the `deep_translator` library: I pass the source and target language codes (for example `en` → `ne`, or `auto` for detection) and get the translated text back.
- **Language detection:** when the source is *Auto Detect*, the app also shows which language it detected, using the `langdetect` library locally (no extra API call).
- **Text-to-speech:** the 🔊 button reads the translation aloud using `gTTS`. It does not support Maithili and Bhojpuri, so for those languages the app says so instead of failing.
- **Copy button:** copies the translation in the visitor's browser using JavaScript (`navigator.clipboard`).

One honest note about the API: `deep_translator` uses Google's **free web translation endpoint**, not the paid Google Cloud Translation API. That means it needs an internet connection, and Google can rate-limit it if too many requests come from one IP address. I actually hit that rate limit while testing, so the app now shows a friendly *"Google Translate is rate-limiting requests right now, please wait a minute"* message instead of crashing with a stack trace. For a production app I would switch to the official Cloud Translation API with an API key.

## What I fixed in the updated version

This project was my first CodeAlpha task, and I came back and improved it after finishing the other tasks. The bugs I found and fixed:

1. **Copy button copied on the wrong machine.** My first version used `pyperclip`, which copies to the clipboard of the computer *running* Streamlit. That worked on my own laptop but would do nothing for a visitor if the app were deployed. Now copying happens in the visitor's browser.
2. **"Detected: Auto (detected)" told the user nothing.** Now the app really detects and shows the language name.
3. **Swap only swapped the dropdowns, not the texts.** Translating back and forth meant retyping. Now both swap together.
4. **Long text failed.** The free endpoint rejects very long input in one request, so long text is now split into chunks at sentence boundaries, translated piece by piece, and joined back.
5. **Translated text was inserted into HTML without escaping.** If the translation contained something like `<b>`, the browser would render it as formatting instead of showing the text. It is now escaped with `html.escape`.
6. **Added the optional features from the task description:** text-to-speech, plus character count and a recent-translations history.

## Project structure

```
language-translator/
├── app.py               # Streamlit interface
├── translator.py        # translation, detection, chunking, text-to-speech
├── tests/
│   └── test_translator.py
└── requirements.txt
```

## How to run

```bash
git clone https://github.com/chhatramani01/CodeAlpha_Tasks.git
cd CodeAlpha_Tasks/language-translator

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py
```

Then open the local URL Streamlit prints (usually http://localhost:8501), type something like *"Hello, how are you?"*, keep the target as Nepali, and press **Translate**.

## How I tested it

The logic in `translator.py` has unit tests that run **without network**, using a fake translator — they check the chunking (no words lost, chunks under the limit), friendly errors for empty text and same-language selection, the rate-limit message, and language detection for English and Nepali text:

```bash
python -m unittest discover tests
# Ran 9 tests ... OK
```

I also tested the Streamlit app itself (it loads, the dropdowns and buttons work, and when Google rate-limited my test requests the app showed the friendly error instead of crashing). Translation *quality* itself depends on Google Translate — for everyday sentences English ↔ Nepali/Hindi works well, but I would not trust it for legal or technical documents without a human checking.

## Limitations and what I would improve next

- Needs internet; the free endpoint can rate-limit (see above). The official Google Cloud Translation API or Microsoft Translator with a key would be the production choice.
- Language detection can guess wrong on very short input (2–3 words), which is why the user can always select the source language manually.
- Text-to-speech is not available for Maithili and Bhojpuri in gTTS.
- Next improvements I have in mind: document/file translation, a pronunciation (romanization) line for Nepali/Hindi output, and saving history between sessions instead of only in memory.

## What I learned

This was my first time building a UI around an AI API, and the main lesson was how much of the work is *around* the API call: keeping state in Streamlit's rerun model, handling errors the API throws at you, chunking long input, and small things like copying to the right clipboard. The translation itself is one line; making it a tool someone can actually use is the rest of the file.
