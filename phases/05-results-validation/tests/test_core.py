"""Unit tests on synthetic data; no 6XG5 validation implied."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))

from calculate_grid import compute_grid
from interaction_metrics import compare


class TestCore(unittest.TestCase):
    def test_grid(self):
        center,size=compute_grid([[0,0,0],[10,7,5]],5)
        self.assertEqual(list(center),[5,3.5,2.5])
        self.assertEqual(list(size),[20,17,15])
    def test_recovery(self):
        result=compare({1,2,3},{2,3,4})
        self.assertEqual(result["recovered"],2)
        self.assertAlmostEqual(result["recall"],2/3)
        self.assertAlmostEqual(result["jaccard"],.5)
    def test_invalid_grid(self):
        with self.assertRaises(ValueError):compute_grid([],5)


if __name__=="__main__":unittest.main()
