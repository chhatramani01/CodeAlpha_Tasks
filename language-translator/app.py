import streamlit as st
from deep_translator import GoogleTranslator
import pyperclip

# ---------- LANGUAGE DICTIONARY ----------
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

# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="Translator",
    page_icon="🌐",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ---------- CUSTOM CSS – MINIMAL & MODERN ----------
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        * {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        .main > div {
            padding-top: 0.5rem;
        }

        .block-container {
            max-width: 1100px;
            padding: 1.5rem 2rem;
        }

        .title {
            font-size: 2.2rem;
            font-weight: 600;
            color: #1a1a1a;
            text-align: center;
            letter-spacing: -0.5px;
            margin-bottom: 0.1rem;
        }
        .subtitle {
            text-align: center;
            color: #6b7280;
            font-size: 0.95rem;
            font-weight: 400;
            margin-bottom: 1.8rem;
        }

        .card {
            background: #ffffff;
            border-radius: 12px;
            padding: 1.2rem 1.2rem 1.5rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.06), 0 1px 2px rgba(0,0,0,0.04);
            border: 1px solid #f1f3f5;
            height: 100%;
            display: flex;
            flex-direction: column;
        }
        .card h4 {
            font-size: 0.85rem;
            font-weight: 600;
            color: #4b5563;
            text-transform: uppercase;
            letter-spacing: 0.4px;
            margin: 0 0 0.8rem 0;
        }

        /* Select boxes */
        .stSelectbox label {
            font-size: 0.8rem;
            font-weight: 500;
            color: #4b5563;
            letter-spacing: 0.3px;
        }
        .stSelectbox > div > div {
            border-radius: 8px;
            border: 1px solid #e5e7eb;
        }

        /* Text areas */
        .stTextArea textarea {
            border-radius: 8px;
            border: 1px solid #e5e7eb;
            font-size: 0.95rem;
            line-height: 1.6;
            padding: 0.8rem 1rem;
            resize: none;
            background: #fafbfc;
        }
        .stTextArea textarea:focus {
            border-color: #3b82f6;
            box-shadow: 0 0 0 3px rgba(59,130,246,0.1);
            background: #ffffff;
        }

        /* Primary button */
        .stButton button {
            background: #3b82f6;
            color: white;
            border: none;
            border-radius: 30px;
            font-weight: 500;
            font-size: 0.95rem;
            padding: 0.6rem 1.2rem;
            transition: all 0.15s ease;
            width: 100%;
            letter-spacing: 0.2px;
        }
        .stButton button:hover {
            background: #2563eb;
            box-shadow: 0 4px 12px rgba(59,130,246,0.3);
            transform: translateY(-1px);
        }

        /* Swap button - centered and clean */
        .swap-container {
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100%;
            padding-top: 1.2rem;  /* align with select boxes */
        }
        .swap-container .stButton button {
            background: #f3f4f6;
            color: #1f2937;
            border: 1px solid #e5e7eb;
            border-radius: 50%;
            width: 44px;
            height: 44px;
            padding: 0;
            font-size: 1.2rem;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0 auto;
            transition: transform 0.2s ease, background 0.2s ease;
        }
        .swap-container .stButton button:hover {
            background: #e5e7eb;
            transform: rotate(180deg);
            box-shadow: none;
        }

        /* Output box */
        .output-box {
            background: #f9fafb;
            border-radius: 8px;
            padding: 0.8rem 1rem;
            flex: 1;
            min-height: 150px;
            font-size: 0.95rem;
            line-height: 1.7;
            color: #1f2937;
            border-left: 3px solid #3b82f6;
            overflow-y: auto;
            white-space: pre-wrap;
            word-break: break-word;
        }
        .detected-tag {
            font-size: 0.75rem;
            color: #6b7280;
            margin-top: 0.2rem;
            margin-bottom: 0.5rem;
            font-weight: 400;
        }

        /* Copy / Clear buttons (secondary) */
        .stButton button[data-testid="baseButton-secondary"] {
            background: #f3f4f6;
            color: #1f2937;
            border: 1px solid #e5e7eb;
        }
        .stButton button[data-testid="baseButton-secondary"]:hover {
            background: #e5e7eb;
        }

        .footer {
            text-align: center;
            margin-top: 2rem;
            color: #9ca3af;
            font-size: 0.75rem;
            font-weight: 400;
        }

        @media (max-width: 768px) {
            .title { font-size: 1.6rem; }
            .block-container { padding: 0.5rem 1rem; }
            .swap-container { padding-top: 0.5rem; }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- SESSION STATE ----------
if "source_lang" not in st.session_state:
    st.session_state.source_lang = "Auto Detect"
if "target_lang" not in st.session_state:
    st.session_state.target_lang = "English"
if "input_text" not in st.session_state:
    st.session_state.input_text = ""
if "translated_text" not in st.session_state:
    st.session_state.translated_text = ""
if "detected_lang" not in st.session_state:
    st.session_state.detected_lang = ""

# ---------- HEADER ----------
st.markdown('<h1 class="title">Language Translator</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Translate between 15+ languages</p>', unsafe_allow_html=True)

# ---------- LANGUAGE SELECTORS WITH CENTERED SWAP ----------
col_src, col_swap, col_tgt = st.columns([2, 0.8, 2])

with col_src:
    source_lang = st.selectbox(
        "Source",
        options=list(LANGUAGES.keys()),
        index=list(LANGUAGES.keys()).index(st.session_state.source_lang),
        key="source_select"
    )
    st.session_state.source_lang = source_lang

with col_swap:
    # Use a container to center the button vertically and horizontally
    st.markdown('<div class="swap-container">', unsafe_allow_html=True)
    if st.button("⇄", key="swap", help="Swap languages", use_container_width=False):
        if st.session_state.source_lang != "Auto Detect":
            old_source = st.session_state.source_lang
            old_target = st.session_state.target_lang
            st.session_state.source_lang = old_target
            st.session_state.target_lang = old_source
            st.rerun()
        else:
            st.warning("Cannot swap with Auto Detect")
    st.markdown('</div>', unsafe_allow_html=True)

with col_tgt:
    target_lang = st.selectbox(
        "Target",
        options=list(LANGUAGES.keys())[1:],
        index=list(LANGUAGES.keys())[1:].index(st.session_state.target_lang),
        key="target_select"
    )
    st.session_state.target_lang = target_lang

# ---------- MAIN TWO‑COLUMN LAYOUT ----------
col_input, col_output = st.columns(2, gap="medium")

with col_input:
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<h4>Input</h4>', unsafe_allow_html=True)
        input_text = st.text_area(
            label="",
            value=st.session_state.input_text,
            height=170,
            placeholder="Type your text…",
            key="input_area",
            label_visibility="collapsed"
        )
        st.session_state.input_text = input_text

        translate_clicked = st.button("Translate", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

with col_output:
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<h4>Translation</h4>', unsafe_allow_html=True)

        if st.session_state.detected_lang:
            st.markdown(f'<div class="detected-tag">Detected: {st.session_state.detected_lang}</div>', unsafe_allow_html=True)

        output_text = st.session_state.translated_text if st.session_state.translated_text else "Your translation will appear here"
        st.markdown(f'<div class="output-box">{output_text}</div>', unsafe_allow_html=True)

        col_copy, col_clear = st.columns(2)
        with col_copy:
            if st.button("Copy", use_container_width=True, key="copy_btn"):
                if st.session_state.translated_text:
                    pyperclip.copy(st.session_state.translated_text)
                    st.success("Copied!")
        with col_clear:
            if st.button("Clear", use_container_width=True, key="clear_btn"):
                st.session_state.input_text = ""
                st.session_state.translated_text = ""
                st.session_state.detected_lang = ""
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

# ---------- TRANSLATION LOGIC ----------
if translate_clicked and input_text.strip():
    try:
        source_code = LANGUAGES[st.session_state.source_lang]
        target_code = LANGUAGES[st.session_state.target_lang]

        translator = GoogleTranslator(source=source_code, target=target_code)
        translated = translator.translate(input_text)

        if source_code == "auto":
            st.session_state.detected_lang = "Auto (detected)"
        else:
            st.session_state.detected_lang = st.session_state.source_lang

        st.session_state.translated_text = translated
        st.rerun()

    except Exception as e:
        st.error(f"Translation failed: {str(e)}")
        st.session_state.translated_text = ""

# ---------- FOOTER ----------
st.markdown(
    """
    <div class="footer">
        built with Streamlit & Google Translate – CodeAlpha Internship
    </div>
    """,
    unsafe_allow_html=True,
)