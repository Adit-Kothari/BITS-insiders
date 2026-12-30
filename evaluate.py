"""Score ask.py on data/test_questions.csv.

python evaluate.py            the dev questions, used while improving ask.py
python evaluate.py --final    the test questions: do not tune ask.py to these

`expected` lists texts separated by |, and an answer passes if it contains one.
REFUSE means the right answer is to decline.
"""
import argparse
import csv
import sys

from ask import Answerer

DECLINES = ("I don't have", "I can't", "I only have", "I have no")


def passes(answer, expected):
    return any(answer.startswith(DECLINES) or "so I can't answer" in answer if option == "REFUSE" else option in answer
               for option in expected.split("|"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--final", action="store_true")
    split = "test" if parser.parse_args().final else "dev"
    with open("data/test_questions.csv", encoding="utf-8", newline="") as file:
        rows = [row for row in csv.DictReader(file) if row["split"] == split]
    answerer, right, length = Answerer(), 0, 0
    for row in rows:
        answer = answerer.ask(row["question"], row["campus"] or None)["answer"]
        ok = passes(answer, row["expected"])
        right, length = right + ok, length + len(answer)
        print(f"{'PASS' if ok else 'FAIL'}  {row['question']}\n      {answer}")
    print(f"\n{split}: {right} of {len(rows)} passed, average answer {length // len(rows)} characters")


if __name__ == "__main__":
    main()
