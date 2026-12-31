import unittest
import pandas as pd
from audit import audit

class Tests(unittest.TestCase):
    def test_duplicates(self):
        report=audit(pd.DataFrame([[2,2],[5,5]]))
        self.assertEqual(report["unique_paths"],1)
        self.assertEqual(report["mean_absolute_change"],3)
    def test_missing(self):
        for value in (float('inf'),float('nan')):
            with self.assertRaises(ValueError):
                audit(pd.DataFrame([[2,value]]))
