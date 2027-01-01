"""Control cases for a displaced miss, duplicate, incomplete or inconsistent input."""
from copy import deepcopy
import csv
import unittest
from history import index, keys, render


def fixture(miss):
    group = {}
    for i, (level, study, *key) in enumerate(sorted(keys)):
        data = group.setdefault(level, {}).setdefault(study, {"windows": []})
        data["windows"].append(dict(window=key, ratio=1.31 if i in miss else 1.30,
                                    passed=i not in miss))
    return group


class HistoryTests(unittest.TestCase):
    def test_equal_scores_cannot_conceal_moved_misses(self):
        before = fixture({0, 1})
        after = fixture({1, 2})
        result = render(before, dict(experiment=before, local20=before, panels=after))
        rows = list(csv.DictReader(result.splitlines()))
        self.assertEqual(len(rows), 1296)
        self.assertEqual([row["rc20_to_21"] for row in rows[:4]],
                         ["cleared", "repeated", "new", "passed"])
        self.assertEqual([row["miss_count"] for row in rows[:4]], ["3", "4", "1", "0"])

    def test_invalid_inputs(self):
        good = fixture(set())
        for defect in ["missing", "duplicate", "decision", "nan"]:
            group = deepcopy(good)
            cells = group["tier2"]["fresh"]["windows"]
            if defect == "missing":
                cells.pop()
            elif defect == "duplicate":
                cells[1] = cells[0]
            elif defect == "decision":
                cells[0]["passed"] = False
            else:
                cells[0]["ratio"] = float("nan")
            with self.subTest(defect=defect), self.assertRaises(ValueError):
                index(group)


if __name__ == "__main__":
    unittest.main()
