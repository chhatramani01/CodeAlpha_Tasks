"""
Small accuracy check for the FAQ chatbot.

I wrote eval_questions.json by paraphrasing my own FAQs the way a
customer might actually ask (different words, short sentences, one
Romanized Nepali question). This script runs all of them through the
bot and reports how many matched the correct FAQ.

Run:
    python evaluate.py
"""

import json
from pathlib import Path

from chatbot import FaqChatbot

BASE_DIR = Path(__file__).parent


def main():
    bot = FaqChatbot()
    with open(BASE_DIR / "eval_questions.json", encoding="utf-8") as f:
        cases = json.load(f)

    correct = 0
    for case in cases:
        result = bot.ask(case["query"])
        ok = result["matched_question"] == case["expected"]
        correct += ok
        mark = "OK  " if ok else "MISS"
        print(f"[{mark}] {case['query']}")
        print(f"       -> matched: {result['matched_question']} "
              f"(confidence {result['confidence']:.2f})")
        if not ok:
            print(f"       -> expected: {case['expected']}")

    total = len(cases)
    print(f"\nAccuracy: {correct}/{total} = {correct / total:.1%}")


if __name__ == "__main__":
    main()
