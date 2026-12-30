"""Score ask.py on questions with known answers.

python evaluate.py            the 30 dev questions, used while improving ask.py
python evaluate.py --final    the 20 questions kept aside at the start
python evaluate.py --hundred  the 100 applicant questions; also writes TEST_RESULTS.md

`expected` lists texts separated by |, and an answer is correct if it contains
one of them. REFUSE means the right answer is to decline.
"""
import argparse
import csv
import sys
from collections import Counter
from datetime import date

from ask import Answerer

DECLINES = ("i don't have", "i can't", "i only", "i have no")
RESULTS = ("correct", "declined", "wrong")


def grade(answer, expected):
    """correct, declined (it said it doesn't know) or wrong."""
    answer = answer.lower()
    declined = answer.startswith(DECLINES) or "so i can't answer" in answer
    for option in expected.split("|"):
        if declined if option == "REFUSE" else option.lower() in answer:
            return "correct"
    return "declined" if declined else "wrong"


def passes(answer, expected):
    return grade(answer, expected) == "correct"


def read(path):
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def write_report(rows, path="TEST_RESULTS.md"):
    total = Counter(row["result"] for row in rows)
    cell = lambda text: " ".join(text.split()).replace("|", "\\|")
    lines = ["# 100-question test", "",
             f"Run on {date.today()} with `python evaluate.py --hundred`. This file is generated, so do not edit it by hand.", "",
             f"**{total['correct']} of {len(rows)} correct, {total['declined']} declined, {total['wrong']} wrong.**", "",
             "- **Correct:** the answer contains the expected fact, or it rightly declined.",
             "- **Declined:** it said it doesn't know, although the answer is in the data.",
             "- **Wrong:** it gave an incorrect or irrelevant answer.", "",
             "The questions and correct answers are in `data/test_100.csv`. They were written before the first run, "
             "from the source documents. After the first run's answers were read, the marking of six questions was corrected: "
             "five rules were too lenient and one was too strict.", "",
             "## By topic", "", "| Topic | Questions | Correct | Declined | Wrong |", "|---|---|---|---|---|"]
    for topic in dict.fromkeys(row["category"] for row in rows):
        count = Counter(row["result"] for row in rows if row["category"] == topic)
        lines.append(f"| {topic} | {sum(count.values())} | " + " | ".join(str(count[r]) for r in RESULTS) + " |")
    lines += ["", "## Every question", "", "| # | Question | Result | Answer given | Correct answer |", "|---|---|---|---|---|"]
    for row in rows:
        answer = cell(row["answer"])
        answer = answer if len(answer) <= 200 else answer[:200].rsplit(" ", 1)[0] + " ..."
        lines.append(f"| {row['number']} | {cell(row['question'])} | {row['result']} | {answer} | {cell(row['correct_answer'])} |")
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        file.write("\n".join(lines) + "\n")
    print(f"Saved {path}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--hundred", action="store_true")
    options = parser.parse_args()
    split = "test" if options.final else "dev"
    rows = (read("data/test_100.csv") if options.hundred
            else [row for row in read("data/test_questions.csv") if row["split"] == split])
    answerer = Answerer()
    for row in rows:
        row["answer"] = answerer.ask(row["question"], row.get("campus") or None)["answer"]
        row["result"] = grade(row["answer"], row["expected"])
        print(f"{row['result'].upper():<9} {row['question']}\n          {row['answer']}")
    total = Counter(row["result"] for row in rows)
    print(f"\n{len(rows)} questions: " + ", ".join(f"{total[r]} {r}" for r in RESULTS))
    if options.hundred:
        write_report(rows)


if __name__ == "__main__":
    main()
