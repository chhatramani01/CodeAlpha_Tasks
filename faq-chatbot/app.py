"""
Streamlit chat UI for the TapToLink FAQ chatbot.

The actual brain is in chatbot.py - this file is only the interface.
I kept them separate so I can test the matching logic without opening
a browser, and so the same bot works from the terminal too.

Run:
    streamlit run app.py
"""

import streamlit as st

from chatbot import FaqChatbot

st.set_page_config(page_title="TapToLink FAQ Bot", page_icon="💬")

# Loading the bot builds the TF-IDF matrix, so cache it instead of
# rebuilding on every rerun (Streamlit reruns the whole script often).
@st.cache_resource
def load_bot():
    return FaqChatbot()


bot = load_bot()

st.title("💬 TapToLink FAQ Chatbot")
st.caption(
    "Ask me about the NFC digital card, price, free trial, WhatsApp "
    "store or ordering. Built by Chhatramani Yadav for the CodeAlpha "
    "AI internship (Task 2)."
)

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Namaste! 🙏 I can answer common questions about "
                       "TapToLink. Try asking: \"How much does it cost?\"",
        }
    ]

# Some ready-made questions so a visitor does not have to think of one.
st.write("**Try one of these:**")
cols = st.columns(3)
quick_questions = [
    "How much does it cost?",
    "How does the NFC card work?",
    "Is there a free trial?",
]
clicked = None
for col, q in zip(cols, quick_questions):
    if col.button(q, use_container_width=True):
        clicked = q

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])
        if message.get("matched"):
            st.caption(
                f"Matched FAQ: \"{message['matched']}\" · "
                f"confidence {message['confidence']:.2f}"
            )

question = st.chat_input("Type your question about TapToLink...") or clicked

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    result = bot.ask(question)

    with st.chat_message("assistant"):
        st.write(result["answer"])
        if result["matched_question"]:
            st.caption(
                f"Matched FAQ: \"{result['matched_question']}\" · "
                f"confidence {result['confidence']:.2f}"
            )
        if result["suggestions"]:
            st.write("You may also want to ask:")
            for suggestion in result["suggestions"]:
                st.write(f"- {suggestion}")

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": result["answer"],
            "matched": result["matched_question"],
            "confidence": result["confidence"],
        }
    )
