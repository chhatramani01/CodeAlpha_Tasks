# CodeAlpha AI Internship Tasks

Hi, I am **Chhatramani Yadav** from Nepal. This repository contains the three projects I completed for my **Artificial Intelligence internship at CodeAlpha**. Each task is in its own folder with the full source code and a README where I have explained what I built, how it works, how I tested it, and what its limitations are.

I chose these three tasks because each one taught me a different side of AI: using an AI API in a real app, classical NLP with TF-IDF, and computer vision with a pretrained deep learning model.

---

## 📁 My tasks

### Task 1 — 🌍 Language Translator

<img src="language-translator/screenshots/demo.svg" width="720" alt="Language Translator demo">

- **Folder:** [`language-translator/`](language-translator/)
- **Tech:** Python, Streamlit, Google Translate (`deep_translator`), gTTS, langdetect
- **What it does:** Translates text between 15 languages, including Nepali, Hindi, Maithili and Bhojpuri, with auto language detection, language/text swapping, copy button, text-to-speech and recent-translation history. I later updated this project and fixed real bugs from my first version (copy button copying on the server's clipboard, fake "detected language" label, long-text failures) — the fixes are documented in its README.
- **Run:**
  ```bash
  cd language-translator
  pip install -r requirements.txt
  streamlit run app.py
  ```

### Task 2 — 💬 Chatbot for FAQs

<img src="faq-chatbot/screenshots/demo.svg" width="720" alt="FAQ Chatbot demo">

- **Folder:** [`faq-chatbot/`](faq-chatbot/)
- **Tech:** Python, scikit-learn (TF-IDF + cosine similarity), Streamlit
- **What it does:** An FAQ chatbot for **TapToLink**, my own NFC digital business card service in Nepal. I wrote 24 real customer FAQs, and the bot matches a user's question to the closest FAQ using text preprocessing (stop-word removal, synonym mapping, light stemming), TF-IDF vectors and cosine similarity — with a confidence threshold so it says "I don't know" instead of guessing. On 24 paraphrased test questions it matched the correct FAQ **23/24 times (95.8%)**.
- **Run:**
  ```bash
  cd faq-chatbot
  pip install -r requirements.txt
  streamlit run app.py     # web chat
  python chatbot.py        # or terminal chat
  ```

### Task 4 — 🎯 Object Detection and Tracking

<img src="object-detection-tracking/screenshots/demo_detection.svg" width="420" alt="Object detection demo"> <img src="object-detection-tracking/screenshots/demo_tracking.svg" width="420" alt="Object tracking demo">

- **Folder:** [`object-detection-tracking/`](object-detection-tracking/)
- **Tech:** Python, OpenCV, YOLOv8n (ONNX Runtime, CPU)
- **What it does:** Detects objects from a webcam, video file or image using the pretrained YOLOv8n model, and tracks each object across frames with a stable ID and movement trail using a SORT-style IoU tracker I wrote myself. It reports unique object counts, saves annotated video, and can log detections to CSV. On my test video it tracked 4 people and 1 bus with stable IDs and no duplicates.
- **Run:**
  ```bash
  cd object-detection-tracking
  pip install -r requirements.txt
  python download_model.py     # one time, downloads the ~13 MB model
  python main.py --source 0    # webcam
  ```

---

## ✅ Testing

Every project has unit tests that run without a camera, browser or network:

```bash
cd language-translator && python -m unittest discover tests   # 9 tests
cd ../faq-chatbot && python -m unittest discover tests        # 7 tests
cd ../object-detection-tracking && python -m unittest discover tests  # 8 tests
```

The FAQ chatbot also has an accuracy evaluation (`python evaluate.py` inside `faq-chatbot/`).

## 🙏 About me

I am a Computer Engineering student at Kantipur Engineering College, Nepal. Along with this internship, I run TapToLink and I am building NyayaLM, a Nepali legal language model, as my major project. This internship was a good chance to practice the applied side of AI — APIs, NLP and computer vision — in small complete projects instead of only notebooks.

**Chhatramani Yadav** · [GitHub @chhatramani01](https://github.com/chhatramani01)
