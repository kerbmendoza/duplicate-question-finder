"""Find near-duplicate questions in a question bank.

Reads a CSV with the columns `id` and `question`, scores every pair of
questions for similarity, and writes the pairs above a threshold to a report.

Two questions that differ only in their numbers ("Find 15% of 80" and
"Find 20% of 60") count as duplicates by default, because they test the same
skill. Use --keep-numbers to treat different numbers as different questions.

Usage:
    python find_duplicates.py sample_questions.csv
    python find_duplicates.py sample_questions.csv --threshold 0.8 --out report.csv
"""
import argparse
import csv
import re
from difflib import SequenceMatcher
from itertools import combinations

NUMBER = re.compile(r"\d+(?:\.\d+)?")
NOT_WORD = re.compile(r"[^a-z0-9<> ]+")


def normalise(text, keep_numbers=False):
    """Lower-case, strip punctuation and (by default) mask numbers."""
    text = text.lower()
    if not keep_numbers:
        text = NUMBER.sub("<num>", text)
    text = NOT_WORD.sub(" ", text)
    return " ".join(text.split())


def similarity(a, b):
    """Score two normalised strings from 0 (different) to 1 (identical).

    The score is the average of two measures:
    - word overlap (Jaccard), which ignores word order
    - character sequence ratio, which rewards the same phrasing
    """
    if a == b:
        return 1.0
    words_a, words_b = set(a.split()), set(b.split())
    if not words_a or not words_b:
        return 0.0
    jaccard = len(words_a & words_b) / len(words_a | words_b)
    sequence = SequenceMatcher(None, a, b).ratio()
    return (jaccard + sequence) / 2


def find_pairs(rows, threshold=0.6, keep_numbers=False):
    """Return (score, id_a, id_b) for every pair at or above the threshold."""
    cleaned = [(row["id"], normalise(row["question"], keep_numbers)) for row in rows]
    pairs = []
    for (id_a, text_a), (id_b, text_b) in combinations(cleaned, 2):
        score = similarity(text_a, text_b)
        if score >= threshold:
            pairs.append((round(score, 3), id_a, id_b))
    return sorted(pairs, reverse=True)


def group_pairs(pairs):
    """Merge overlapping pairs into groups: A~B and B~C gives {A, B, C}."""
    parent = {}

    def find(item):
        parent.setdefault(item, item)
        while parent[item] != item:
            parent[item] = parent[parent[item]]
            item = parent[item]
        return item

    for _, id_a, id_b in pairs:
        parent[find(id_a)] = find(id_b)

    groups = {}
    for item in parent:
        groups.setdefault(find(item), []).append(item)
    return sorted(sorted(group) for group in groups.values())


def load_rows(path):
    with open(path, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if rows and not {"id", "question"} <= set(rows[0]):
        raise ValueError("The CSV needs the columns 'id' and 'question'.")
    return rows


def main():
    parser = argparse.ArgumentParser(description="Find near-duplicate questions.")
    parser.add_argument("csv_path", help="CSV file with the columns id, question")
    parser.add_argument("--threshold", type=float, default=0.6,
                        help="similarity from 0 to 1 that counts as a duplicate (default 0.6)")
    parser.add_argument("--keep-numbers", action="store_true",
                        help="treat questions with different numbers as different")
    parser.add_argument("--out", help="write the pairs to this CSV file")
    args = parser.parse_args()

    rows = load_rows(args.csv_path)
    questions = {row["id"]: row["question"] for row in rows}
    pairs = find_pairs(rows, args.threshold, args.keep_numbers)

    print(f"Checked {len(rows)} questions, found {len(pairs)} duplicate pairs.\n")
    for score, id_a, id_b in pairs:
        print(f"{score:.2f}  {id_a}: {questions[id_a]}")
        print(f"      {id_b}: {questions[id_b]}\n")

    groups = group_pairs(pairs)
    if groups:
        print("Groups (keep one question from each):")
        for group in groups:
            print("  " + ", ".join(group))

    if args.out:
        with open(args.out, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["score", "id_a", "id_b", "question_a", "question_b"])
            for score, id_a, id_b in pairs:
                writer.writerow([score, id_a, id_b, questions[id_a], questions[id_b]])
        print(f"\nWrote {args.out}")


if __name__ == "__main__":
    main()
