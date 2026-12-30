"""Score ask.py on questions with known answers.

python evaluate.py            the 30 dev questions, used while improving ask.py
python evaluate.py --final    the 20 questions kept aside at the start
python evaluate.py --hundred  the 100 applicant questions; also writes TEST_RESULTS.md
python evaluate.py --sources  can the answers to the 100 questions be found at all?
                              Checks what search passes to Gemini. Needs no key.

Add --simple to score the version without Gemini. If the free Gemini limit runs
out, run the same command later: finished answers are kept.

Marks corrected by a person are in data/hand_checks.csv. A correction is used only
when the answer is word for word the one that was checked.

`expected` lists texts separated by |, and an answer is correct if it contains
one of them. REFUSE means the right answer is to decline.
"""
import argparse
import csv
import sys
from collections import Counter
from datetime import date

from ask import choose_answerer
from llm import LLMError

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


def hand_check(rows):
    """Replace automatic marks with the marks a person gave to exactly the same answers."""
    checks = {(c["question"], c["answer"]): c for c in read("data/hand_checks.csv")}
    changed = 0
    for row in rows:
        check = checks.get((row["question"], row["answer"]))
        if check and check["result"] != row["result"]:
            row["result"], changed = check["result"], changed + 1
    return changed


def check_sources(rows):
    """Is the expected text anywhere in the facts and passages given to Gemini?"""
    from rag import RagAnswerer
    answerer, missing = RagAnswerer(), []
    rows = [row for row in rows if row["expected"] != "REFUSE"]
    plain = lambda text: text.lower().replace(",", "")
    for row in rows:
        text = plain(" ".join(text for text, _ in answerer.sources(row["question"]).values()))
        if not any(plain(option) in text for option in row["expected"].split("|")):
            missing.append(row["question"])
    print("Not found in the sources:", *missing, sep="\n  ")
    print(f"\nThe sources contain the expected text for {len(rows) - len(missing)} of {len(rows)} answerable questions.")


def write_report(rows, version, changed, path="TEST_RESULTS.md"):
    total = Counter(row["result"] for row in rows)
    cell = lambda text: " ".join(text.split()).replace("|", "\\|")
    lines = ["# 100-question test", "",
             f"Run on {date.today()} with `python evaluate.py --hundred`, using {version}. This file is generated, so do not edit it by hand.", "",
             f"**{total['correct']} of {len(rows)} correct, {total['declined']} declined, {total['wrong']} wrong.**", "",
             "- **Correct:** the answer contains the expected fact, or it rightly declined.",
             "- **Declined:** it said it doesn't know, although the answer is in the data.",
             "- **Wrong:** it gave an incorrect or irrelevant answer.", "",
             "The questions and correct answers are in `data/test_100.csv`. They were written before the first run, "
             "from the source documents. After the first run's answers were read, the marking of six questions was corrected: "
             "five rules were too lenient and one was too strict. More wordings were accepted before Gemini was first tested. "
             f"In this run, {changed} automatic marks were corrected by hand; see `data/hand_checks.csv`.", "",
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
    parser.add_argument("--sources", action="store_true")
    parser.add_argument("--simple", action="store_true")
    options = parser.parse_args()
    if options.sources:
        return check_sources(read("data/test_100.csv"))
    split = "test" if options.final else "dev"
    rows = (read("data/test_100.csv") if options.hundred
            else [row for row in read("data/test_questions.csv") if row["split"] == split])
    answerer = choose_answerer(options.simple)
    for number, row in enumerate(rows, start=1):
        try:
            result = answerer.ask(row["question"], row.get("campus") or None)
        except LLMError as error:
            sys.exit(f"\nStopped at question {number} of {len(rows)}: {error}\n"
                     "The finished answers are saved. Run the same command again later to continue.")
        row["answer"] = result["answer"]
        row["result"] = grade(row["answer"], row["expected"])
        print(f"{row['result'].upper():<9} {row['question']}\n          {row['answer']}"
              + (f"\n          ({result['from']})" if result["from"].startswith("refused") else ""))
    changed = hand_check(rows) if options.hundred else 0
    total = Counter(row["result"] for row in rows)
    if changed:
        print(f"\n{changed} marks corrected by hand (data/hand_checks.csv).")
    print(f"\n{len(rows)} questions: " + ", ".join(f"{total[r]} {r}" for r in RESULTS))
    if options.hundred:
        write_report(rows, "the simple version" if type(answerer).__name__ == "Answerer" else "Gemini and both searches", changed)


if __name__ == "__main__":
    main()
