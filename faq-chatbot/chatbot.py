"""
FAQ chatbot core for TapToLink.

CodeAlpha AI internship - Task 2 (Chatbot for FAQs)
Chhatramani Yadav

Idea is simple: I collected real questions people ask me about TapToLink
(my NFC digital business card service), stored them in faqs.json, and
when a user types a question this code finds the FAQ question that is
most similar to it and returns that answer.

Similarity is TF-IDF + cosine similarity from scikit-learn. I first
tried plain keyword matching but it failed badly when people asked the
same thing in different words, e.g. "kati paisa lagcha?" style English
like "what is the charge?" instead of "what is the price?". TF-IDF with
a small synonym list handles that much better.

Run it in the terminal:
    python chatbot.py

Or use the web UI:
    streamlit run app.py
"""

import json
import re
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = Path(__file__).parent
FAQ_FILE = BASE_DIR / "faqs.json"

# Below this score I don't trust the match, so the bot says it does not
# know instead of giving a wrong answer confidently. I picked 0.18 by
# testing paraphrased questions in evaluate.py - lower than this started
# matching unrelated questions.
CONFIDENCE_THRESHOLD = 0.18

STOP_WORDS = {
    "a", "an", "the", "is", "are", "am", "do", "does", "did", "i", "me",
    "my", "we", "you", "your", "it", "its", "to", "of", "for", "in", "on",
    "at", "and", "or", "if", "so", "can", "could", "will", "would",
    "please", "tell", "give", "about", "with", "from", "this", "that",
    "there", "any", "have", "has", "get", "got",
}

# People use many words for the same thing. Mapping them to one common
# word before TF-IDF helped a lot in my tests. This is a small manual
# list, not a full thesaurus - I only added words I actually saw in
# customer messages.
SYNONYMS = {
    "cost": "price", "charge": "price", "rate": "price", "fee": "price",
    "paisa": "price", "kati": "price", "amount": "price",
    "buy": "order", "purchase": "order", "book": "order",
    "mobile": "phone", "cell": "phone",
    "location": "address", "located": "address",
    "edit": "update", "change": "update", "modify": "update",
    "shop": "store", "sell": "store",
    "website": "web", "site": "web", "webpage": "web",
    "renewal": "renew", "expire": "renew", "expiry": "renew",
    "lost": "replacement", "broken": "replacement", "damage": "replacement",
    "safe": "privacy", "secure": "privacy", "security": "privacy",
}


def stem(word):
    """Very light stemming.

    A proper stemmer (NLTK PorterStemmer) is better, but for this small
    FAQ set stripping common endings was enough and keeps the project
    free from NLTK data downloads, which gave me trouble on a fresh
    machine. 'cards' -> 'card', 'ordering' -> 'order' type of thing.
    """
    for suffix in ("ing", "edly", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def preprocess(text):
    """Clean one piece of text and return a list of tokens.

    Steps: lowercase, keep only letters/numbers, split, drop stop
    words, map synonyms, light stemming.
    """
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    tokens = []
    for word in text.split():
        if word in STOP_WORDS:
            continue
        word = SYNONYMS.get(word, word)
        tokens.append(stem(word))
    return tokens


class FaqChatbot:
    def __init__(self, faq_file=FAQ_FILE):
        with open(faq_file, encoding="utf-8") as f:
            self.faqs = json.load(f)

        # I index the question plus its keywords. Keywords are repeated
        # once extra because a keyword hit is a strong signal - e.g. the
        # word "esewa" only appears in the payment FAQ.
        documents = [
            faq["question"] + " " + faq.get("keywords", "") + " " + faq.get("keywords", "")
            for faq in self.faqs
        ]

        self.vectorizer = TfidfVectorizer(
            tokenizer=preprocess,
            preprocessor=None,      # my tokenizer already lowercases
            token_pattern=None,     # using custom tokenizer, not regex
            ngram_range=(1, 2),     # "free trial", "qr code" as one unit
            sublinear_tf=True,
        )
        self.faq_vectors = self.vectorizer.fit_transform(documents)

    def ask(self, user_question):
        """Return a dict with the best answer and how confident we are."""
        user_question = (user_question or "").strip()
        if not user_question:
            return {
                "answer": "Please type a question first. For example: \"How much does it cost?\"",
                "matched_question": None,
                "confidence": 0.0,
                "suggestions": [],
            }

        query_vector = self.vectorizer.transform([user_question])
        scores = cosine_similarity(query_vector, self.faq_vectors)[0]

        # indices sorted by score, best first
        ranked = scores.argsort()[::-1]
        best = ranked[0]
        best_score = float(scores[best])

        suggestions = [
            self.faqs[i]["question"] for i in ranked[1:4] if scores[i] > 0.05
        ]

        if best_score < CONFIDENCE_THRESHOLD:
            return {
                "answer": (
                    "Sorry, I don't have an answer for that yet. "
                    "You can ask me about price, ordering, the NFC card, "
                    "the WhatsApp store or the free trial - or message us "
                    "directly on WhatsApp at +977 9817321405."
                ),
                "matched_question": None,
                "confidence": best_score,
                "suggestions": suggestions,
            }

        return {
            "answer": self.faqs[best]["answer"],
            "matched_question": self.faqs[best]["question"],
            "confidence": best_score,
            "suggestions": suggestions,
        }


def run_cli():
    bot = FaqChatbot()
    print("TapToLink FAQ chatbot")
    print("Ask me anything about TapToLink. Type 'quit' to stop.\n")
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break
        if question.lower() in ("quit", "exit", "bye"):
            print("Bot: Bye! Message us on WhatsApp if you need anything else.")
            break
        result = bot.ask(question)
        print(f"Bot: {result['answer']}")
        if result["matched_question"]:
            print(f"     (matched: \"{result['matched_question']}\" "
                  f"confidence {result['confidence']:.2f})")
        print()


if __name__ == "__main__":
    run_cli()
