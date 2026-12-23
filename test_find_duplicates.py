import unittest

from find_duplicates import find_pairs, group_pairs, normalise, similarity


class NormaliseTests(unittest.TestCase):
    def test_masks_numbers_and_punctuation(self):
        self.assertEqual(normalise("Calculate 15% of 80."), "calculate <num> of <num>")

    def test_keeps_numbers_when_asked(self):
        self.assertEqual(normalise("Calculate 15% of 80.", keep_numbers=True), "calculate 15 of 80")


class SimilarityTests(unittest.TestCase):
    def test_identical_text_scores_one(self):
        self.assertEqual(similarity("solve for x", "solve for x"), 1.0)

    def test_unrelated_text_scores_low(self):
        self.assertLess(similarity("convert <num> km to metres", "find the hypotenuse"), 0.4)

    def test_empty_text_scores_zero(self):
        self.assertEqual(similarity("", "solve for x"), 0.0)


class FindPairsTests(unittest.TestCase):
    rows = [
        {"id": "A", "question": "Calculate 15% of 80."},
        {"id": "B", "question": "Calculate 20% of 60."},
        {"id": "C", "question": "Find the mean of 4, 8 and 15."},
        {"id": "D", "question": "Find the median of 4, 8 and 15."},
    ]

    def test_same_question_with_new_numbers_is_a_duplicate(self):
        self.assertIn((1.0, "A", "B"), find_pairs(self.rows))

    def test_keep_numbers_separates_them(self):
        pairs = find_pairs(self.rows, threshold=0.95, keep_numbers=True)
        self.assertNotIn("A", [p[1] for p in pairs])

    def test_mean_and_median_are_not_merged_at_a_strict_threshold(self):
        pairs = find_pairs(self.rows, threshold=0.95)
        self.assertEqual(pairs, [(1.0, "A", "B")])


class GroupPairsTests(unittest.TestCase):
    def test_chains_merge_into_one_group(self):
        pairs = [(0.9, "A", "B"), (0.8, "B", "C"), (0.9, "X", "Y")]
        self.assertEqual(group_pairs(pairs), [["A", "B", "C"], ["X", "Y"]])


if __name__ == "__main__":
    unittest.main()
