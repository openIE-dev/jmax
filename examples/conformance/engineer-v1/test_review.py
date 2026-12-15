import unittest
from review import check, reference


class Review(unittest.TestCase):
    def test_accepts_reference(self):
        values = list(map(float, reference()))
        self.assertEqual(values, check(values))

    def test_rejects_bad_values(self):
        values = list(map(float, reference()))
        for position in range(len(values)):
            with self.subTest(position=position):
                altered = values.copy()
                altered[position] *= 1.01
                with self.assertRaises(ValueError):
                    check(altered)
        for altered in [values[:-1], values+[0], None, [float("nan")]*11,
                        [float("inf")]*11, [True]*11]:
            with self.assertRaises(ValueError):
                check(altered)


if __name__ == "__main__":
    unittest.main()
