import unittest
import tempfile
from pathlib import Path
import pandas as pd
from analyze import evaluate
from queue_demo import run

class TestPhaseSeven(unittest.TestCase):
    def test_metrics(self):
        data = pd.DataFrame(dict(id=list("abcd"),active=[1,0,1,0],score=[-4,-3,-2,-1]))
        result = evaluate(data, 0.5)
        self.assertAlmostEqual(result["auc"], 0.75)
        self.assertAlmostEqual(result["ef"], 1.0)
    def test_tie(self):
        data = pd.DataFrame(dict(id=list("abcd"),active=[1,0,1,0],score=[-4,-4,-2,-1]))
        self.assertAlmostEqual(evaluate(data, 0.25)["expected_hits"], 0.5)
    def test_invalid(self):
        data = pd.DataFrame(dict(id=["a","a"],active=[1,0],score=[-2,-1]))
        with self.assertRaises(ValueError):
            evaluate(data, .5)
    def test_restart(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"jobs.db"
            expected = [("done",3),("failed",1)]
            self.assertEqual(run(path,[2,3,-1,4]),expected)
            self.assertEqual(run(path,[2,3,-1,4]),expected)

if __name__ == "__main__":
    unittest.main()
