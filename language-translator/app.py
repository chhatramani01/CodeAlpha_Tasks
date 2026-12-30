"""
Language Translator - Streamlit UI.

CodeAlpha AI internship - Task 1 (Language Translation Tool)
Chhatramani Yadav

Run:
    streamlit run app.py

The translation logic lives in translator.py; this file is only the
interface. Things I fixed in this updated version (details in the
README): the copy button now copies in the visitor's browser instead
of the server's clipboard, Auto Detect shows the actually detected
language, swap also swaps the texts, long text is chunked, and the
optional text-to-speech button from the task description is added.
"""

import html
import json

import streamlit as st
import streamlit.components.v1 as components

from translator import (
    LANGUAGES,
    TranslationError,
    detect_language,
    text_to_speech,
    translate_text,
)

st.set_page_config(page_title="Translator", page_icon="🌐", layout="centered")

# ---------- small custom CSS, keeping my original look ----------
st.markdown(
    """
    <style>
        .title { font-size: 2.2rem; font-weight: 600; text-align: center;
                 margin-bottom: 0.1rem; }
        .subtitle { text-align: center; color: #6b7280;
                    margin-bottom: 1.8rem; }
        .output-box { background: #f9fafb; border-radius: 8px;
                      padding: 0.8rem 1rem; min-height: 150px;
                      line-height: 1.7; border-left: 3px solid #3b82f6;
                      white-space: pre-wrap; word-break: break-word; }
        .footer { text-align: center; margin-top: 2rem; color: #9ca3af;
                  font-size: 0.75rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- session state ----------
# Streamlit reruns this whole script on every click, so anything that
# must survive a rerun (chosen languages, texts, history) goes here.
defaults = {
    "source_lang": "Auto Detect",
    "target_lang": "Nepali",
    "input_text": "",
    "translated_text": "",
    "detected_lang": "",
    "history": [],
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

def do_swap():
    """Swap button callback.

    This runs before the widgets are drawn again, which matters:
    Streamlit does not allow changing a widget's session-state value
    after the widget has been created in the same run.
    """
    if st.session_state.source_lang == "Auto Detect":
        st.session_state.swap_warning = True
        return
    st.session_state.swap_warning = False
    # swap languages AND texts, so I can translate back and forth
    # without retyping (my first version only swapped the dropdowns,
    # which was confusing)
    st.session_state.source_lang, st.session_state.target_lang = (
        st.session_state.target_lang,
        st.session_state.source_lang,
    )
    st.session_state.input_text, st.session_state.translated_text = (
        st.session_state.translated_text,
        st.session_state.input_text,
    )
    st.session_state.detected_lang = ""


def do_clear():
    st.session_state.input_text = ""
    st.session_state.translated_text = ""
    st.session_state.detected_lang = ""


st.markdown('<h1 class="title">Language Translator</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="subtitle">Translate between 15 languages, including '
    "Nepali, Maithili and Bhojpuri</p>",
    unsafe_allow_html=True,
)

# ---------- language selectors + swap ----------
col_src, col_swap, col_tgt = st.columns([2, 0.8, 2])

with col_src:
    st.selectbox("Source", options=list(LANGUAGES.keys()), key="source_lang")

with col_swap:
    st.write("")  # little spacer so the button aligns with the dropdowns
    st.button("⇄", help="Swap languages", use_container_width=True,
              on_click=do_swap)
    if st.session_state.get("swap_warning"):
        st.warning("Cannot swap when source is Auto Detect. "
                   "Please select the source language first.")

with col_tgt:
    # target cannot be "Auto Detect", so skip the first entry
    st.selectbox("Target", options=list(LANGUAGES.keys())[1:], key="target_lang")

# ---------- input / output ----------
col_input, col_output = st.columns(2, gap="medium")

with col_input:
    st.markdown("#### Input")
    st.text_area(
        "Text to translate",
        height=170,
        placeholder="Type your text…",
        key="input_text",
        label_visibility="collapsed",
    )
    st.caption(f"{len(st.session_state.input_text)} characters")
    translate_clicked = st.button("Translate", use_container_width=True,
                                  type="primary")

with col_output:
    st.markdown("#### Translation")
    if st.session_state.detected_lang:
        st.caption(f"Detected language: {st.session_state.detected_lang}")

    output = st.session_state.translated_text or "Your translation will appear here"
    # html.escape is important: without it, if someone translates text
    # containing <b> or <script>, the browser would render it as HTML
    # instead of showing the text.
    st.markdown(
        f'<div class="output-box">{html.escape(output)}</div>',
        unsafe_allow_html=True,
    )

    col_copy, col_clear = st.columns(2)
    with col_copy:
        if st.session_state.translated_text:
            # Copy in the visitor's browser with JavaScript. My first
            # version used pyperclip, which copies on the machine
            # running Streamlit - fine on my own laptop, useless when
            # the app is deployed for other people.
            components.html(
                f"""
                <button onclick="navigator.clipboard.writeText(
                    {json.dumps(st.session_state.translated_text)});
                    this.innerText='Copied!';"
                    style="width:100%;padding:0.45rem;border-radius:8px;
                           border:1px solid #e5e7eb;background:#f3f4f6;
                           cursor:pointer;font-size:0.9rem;">
                    Copy
                </button>
                """,
                height=42,
            )
    with col_clear:
        st.button("Clear", use_container_width=True, on_click=do_clear)

    # optional text-to-speech from the task description
    if st.session_state.translated_text:
        if st.button("🔊 Listen to translation"):
            audio = text_to_speech(
                st.session_state.translated_text, st.session_state.target_lang
            )
            if audio:
                st.audio(audio, format="audio/mp3")
            else:
                st.info(
                    f"Text-to-speech is not available for "
                    f"{st.session_state.target_lang} yet."
                )

# ---------- translation action ----------
if translate_clicked:
    try:
        translated = translate_text(
            st.session_state.input_text,
            st.session_state.source_lang,
            st.session_state.target_lang,
        )
        st.session_state.translated_text = translated

        if st.session_state.source_lang == "Auto Detect":
            st.session_state.detected_lang = (
                detect_language(st.session_state.input_text) or ""
            )
        else:
            st.session_state.detected_lang = ""

        st.session_state.history.insert(
            0,
            (
                st.session_state.source_lang,
                st.session_state.target_lang,
                st.session_state.input_text,
                translated,
            ),
        )
        st.session_state.history = st.session_state.history[:5]
        st.rerun()
    except TranslationError as exc:
        st.error(str(exc))

# ---------- recent history ----------
if st.session_state.history:
    with st.expander("Recent translations"):
        for src, tgt, original, translated in st.session_state.history:
            st.write(f"**{src} → {tgt}**")
            st.write(original)
            st.write(f"➡️ {translated}")
            st.divider()

st.markdown(
    '<div class="footer">Built with Streamlit & Google Translate '
    "– CodeAlpha Internship · Chhatramani Yadav</div>",
    unsafe_allow_html=True,
)
