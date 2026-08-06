## 🌍 Language Translator – CodeAlpha Internship Project

> **Built as part of the CodeAlpha Internship -  Artificial Intelligence Track**

A beautiful, interactive language translation tool powered by **Streamlit** and the **Google Translate API** (via `deep_translator`). Translate text between 15+ languages with a single click – including Nepali, Hindi, Maithili, Bhojpuri, and many more.

---

## Features

- **Auto‑detect** source language (or choose manually)
- **15 languages** – English, Nepali, Hindi, Maithili, Bhojpuri, Spanish, French, German, Chinese, Japanese, Arabic, Russian, Portuguese, Italian, Korean
- **Swap** source and target languages instantly
- **Copy** translated text to clipboard
- **Clean & responsive** UI with custom CSS gradients and animations
- **Session state** preserves your text and selections across interactions
- **Error handling** for network issues or invalid inputs

---

## Code Concepts

This project uses several important concepts that are common in AI‑powered web apps. Here’s what they do and why they’re used:

### 1. **Streamlit – The Web App Framework**
Streamlit lets us turn Python scripts into interactive web apps without writing HTML/CSS/JavaScript. You simply define widgets (like dropdowns, text areas, buttons) and Streamlit handles the rendering and user interaction. It’s perfect for prototyping AI tools because you can focus on logic, not front‑end code.

### 2. **GoogleTranslator (from `deep_translator`)**
This is a Python wrapper around Google’s free translation API. We give it the source language code (e.g., `'en'` for English) and the target language code (e.g., `'ne'` for Nepali), then call `.translate(text)`. It sends a request to Google’s servers and returns the translated string. The `'auto'` source tells Google to detect the language automatically.

### 3. **Session State (`st.session_state`)**
Streamlit re‑runs the entire script every time a user interacts with a widget (like clicking a button). To preserve data (e.g., the translated text, the chosen languages) across these re‑runs, we use `st.session_state`. It acts like a persistent dictionary that keeps values alive during the user’s session. This is essential for features like swapping languages without losing the input text.

### 4. **Event Handling (Button Clicks)**
When the user clicks the **Translate** button, we check if the input is not empty, then call the translator. The result is stored in `session_state` and displayed on the screen. The **Swap** button swaps the source and target languages (if the source is not “Auto Detect”) and triggers a rerun to update the UI.

### 5. **Custom CSS for Beautiful UI**
Streamlit allows embedding raw CSS using `st.markdown()` with the `unsafe_allow_html=True` flag. We defined a gradient background, rounded boxes, hover effects, and responsive layouts to make the tool look polished and professional – without needing a separate CSS file.

### 6. **Clipboard Integration with `pyperclip`**
The **Copy** button uses the `pyperclip` library to copy the translated text to the system clipboard. This is a simple user convenience that makes the tool more practical.

---

## 🚀 How to Run the Project

1. **Clone the repository**
   ```bash
   git clone https://github.com/chhatramani01/language-translator.git
   cd language-translator
    ```
2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash  
   pip install -r requirements.txt
   ```
4. **Run the Streamlit app**
   ```bash
   streamlit run app.py
   ```  
