# 💬 FAQ Chatbot — TapToLink Assistant

**CodeAlpha Artificial Intelligence Internship · Task 2 (Chatbot for FAQs)**
**By Chhatramani Yadav**

## What I built

![TapToLink FAQ Chatbot demo](screenshots/demo.svg)

*Demo: asking the bot "kati paisa lagcha card ko lagi?" (Romanized Nepali for "how much does the card cost?") and getting the price answer with the matched FAQ and confidence score.*

For this task I did not want to make a chatbot on a random topic from the internet. I run a small service in Nepal called **TapToLink** (NFC digital business cards), and customers keep asking me the same questions on WhatsApp — *"price kati ho?"*, *"NFC nabhako phone ma chalcha?"*, *"free trial cha?"*. So I built this chatbot to answer those real questions.

The bot has **24 frequently asked questions** about TapToLink (price, free trial, how the NFC card works, ordering, payment, WhatsApp store, etc.). When a user types a question in their own words, the bot finds the most similar FAQ and replies with that answer. It works in two ways:

1. **Web chat UI** (Streamlit) — `streamlit run app.py`
2. **Terminal chat** — `python chatbot.py`

## How it works

The flow is simple, and I can explain every step:

1. **Collect FAQs** — I wrote the questions and answers myself in `faqs.json`, based on questions customers actually ask me. Each FAQ also has a `keywords` field with related words (for example the payment FAQ has `esewa khalti bank transfer`).
2. **Preprocess the text** — both the FAQ questions and the user's question go through the same cleaning in `chatbot.py`: lowercase, remove punctuation, remove stop words (*the, is, a, please…*), map synonyms to one word (*cost / charge / rate / paisa → price*), and light stemming (*cards → card*, *ordering → order*).
3. **TF-IDF + cosine similarity** — I convert all FAQ questions into TF-IDF vectors using scikit-learn (with 1–2 word n-grams, so *"free trial"* and *"qr code"* count as units). The user's question becomes a vector too, and cosine similarity tells me which FAQ is closest.
4. **Confidence threshold** — if the best score is below **0.18**, the bot honestly says *"Sorry, I don't have an answer for that yet"* and suggests topics, instead of giving a wrong answer with full confidence. The UI also shows the matched FAQ and the confidence score, so the matching is not a black box.

### Why I did it this way

- My first idea was simple keyword matching, but it failed when people asked the same thing in different words. *"What is the charge?"* did not match *"How much does it cost?"* until I added synonym mapping + TF-IDF.
- The task suggested NLTK or spaCy for preprocessing. I tried that route, but NLTK needs separate data downloads (punkt, stopwords) which broke on a fresh setup. Since my FAQ set is small, I wrote the tokenizer/stemmer myself in ~30 lines — no downloads, and I understand exactly what it does. If the FAQ set grows to hundreds of questions, I would switch to a proper stemmer or sentence embeddings.
- I kept the brain (`chatbot.py`) separate from the UI (`app.py`) so I can test the matching logic without opening a browser, and reuse the same bot in the terminal.

## Project structure

```
faq-chatbot/
├── faqs.json            # 24 questions, answers and keywords (my data)
├── chatbot.py           # preprocessing, TF-IDF matching, terminal chat
├── app.py               # Streamlit chat interface
├── evaluate.py          # accuracy check on paraphrased questions
├── eval_questions.json  # 24 paraphrased test questions
├── tests/
│   └── test_chatbot.py  # unit tests
└── requirements.txt
```

## How to run

```bash
git clone https://github.com/chhatramani01/CodeAlpha_Tasks.git
cd CodeAlpha_Tasks/faq-chatbot

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py            # web UI
# or
python chatbot.py               # terminal chat
```

Example conversation:

```
You: kati paisa lagcha card ko lagi?
Bot: Our featured Digital Card Pro plan is Rs 999 per year. Setup and
     support are free, and you can try it first with a 3-day free trial
     before paying anything.
     (matched: "How much does TapToLink cost?" confidence 0.57)

You: What is the weather today?
Bot: Sorry, I don't have an answer for that yet. You can ask me about
     price, ordering, the NFC card, the WhatsApp store or the free
     trial - or message us directly on WhatsApp at +977 9817321405.
```

## How I tested it

Checking only with the exact FAQ questions would be cheating — of course those match. So I wrote `eval_questions.json` with **24 paraphrased questions** the way a customer might really type them (different words, short sentences, one in Romanized Nepali) and measured how many matched the correct FAQ:

```bash
python evaluate.py
# Accuracy: 23/24 = 95.8%
```

The one miss is *"Give me your contact number"*, which matched *"Can customers save my number from the profile?"* instead of *"How can I contact TapToLink?"* — both FAQs talk about contact numbers, so TF-IDF gets confused. I kept this result in the open instead of hiding it; fixing it properly needs either more training examples per FAQ or semantic embeddings.

There are also unit tests for preprocessing and matching:

```bash
python -m unittest discover tests
# Ran 7 tests ... OK
```

## Limitations and what I would improve next

- It only answers questions similar to the 24 FAQs. It does not generate new answers like an LLM — that is a deliberate choice, because for a business bot a wrong invented price is worse than "I don't know".
- Romanized Nepali works only for a few words I added manually (*kati, paisa*). Full Romanized Nepali support is something I am separately interested in, but it needs a bigger dataset.
- Next step if I continue this: replace TF-IDF with sentence embeddings (for example a multilingual MiniLM model) so *"contact number dinus"* and *"how can I reach you"* match by meaning, not just shared words. I would also log unanswered questions so I know which FAQs to add.

## What I learned

The biggest lesson was that the data matters more than the algorithm. TF-IDF + cosine similarity is a few lines with scikit-learn, but the accuracy came from writing good FAQs, adding keywords, and handling synonyms the way my customers actually speak. The confidence threshold was the second lesson — a bot that admits it does not know is more useful than one that always answers something.
