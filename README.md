# Duplicate question finder

A small Python script that finds near-duplicate questions in a question bank, so a reviewer can remove repeats before a set is published.

It has no dependencies beyond the Python standard library.

## Why

When several people write practice questions for the same topic, the same question turns up more than once: sometimes word for word, sometimes with new numbers, sometimes reworded. Checking a few hundred questions by eye is slow and easy to get wrong. This script does the first pass and leaves the decision to a person.

## How it works

1. Each question is normalised: lower case, punctuation removed, and numbers replaced with a placeholder. "Calculate 15% of 80" and "Calculate 20% of 60" become the same text, because they test the same skill.
2. Every pair of questions gets a similarity score from 0 to 1. The score is the average of word overlap (which ignores word order) and character sequence similarity (which rewards the same phrasing).
3. Pairs at or above the threshold are reported, highest first, and overlapping pairs are merged into groups.

## Run it

```bash
python find_duplicates.py sample_questions.csv
```

Output for the sample file:

```
Checked 14 questions, found 7 duplicate pairs.

1.00  Q06: Solve for x: 3x + 7 = 22.
      Q07: Solve for x: 5x + 2 = 27.
...
0.85  Q10: Find the mean of 4, 8, 15, 16 and 23.
      Q11: Find the median of 4, 8, 15, 16 and 23.

0.67  Q08: A cylinder has radius 3 m and height 10 m. Find its volume.
      Q09: Find the volume of a cylinder with radius 3 m and height 10 m.
...
Groups (keep one question from each):
  Q01, Q02, Q03
  Q04, Q05
  Q06, Q07
  Q08, Q09
  Q10, Q11
```

Options:

| Option | What it does |
|---|---|
| `--threshold 0.8` | Raise or lower the score that counts as a duplicate (default 0.6) |
| `--keep-numbers` | Treat questions with different numbers as different questions |
| `--out report.csv` | Save the pairs to a CSV file |

The input CSV needs two columns, `id` and `question`.

## Limits

The script compares wording, not meaning. In the sample, "find the mean" and "find the median" score 0.85 because only one word differs, yet they are different questions. That is why the output is a list for a person to review, not an automatic delete.

It compares every pair, so it suits question sets in the hundreds or low thousands, not millions.

## Tests

```bash
python -m unittest
```

## Author

Kerby Mendoza. The sample questions are my own and were written for this project.
