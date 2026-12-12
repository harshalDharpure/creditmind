import unittest
from app import assess

class AssessmentTest(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(assess({'income': 100000, 'debt': 20000, 'amount': 500000})['score'], 82)

    def test_bad_values(self):
        for value in (0, -1, True, '1', float('inf'), float('nan')):
            with self.subTest(value=value), self.assertRaises(ValueError):
                assess({'income': value, 'debt': 0, 'amount': 1})

if __name__ == '__main__':
    unittest.main()
