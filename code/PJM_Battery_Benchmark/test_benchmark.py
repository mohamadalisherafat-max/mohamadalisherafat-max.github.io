import unittest
from benchmark import ETA, fit, np, simulate, tune


class DispatchTests(unittest.TestCase):
    def test_timing_and_losses(self):
        f = simulate([100, 10, 80], limits=(20, 90))
        self.assertEqual(list(f.end_mwh), [0, 1, 0])
        self.assertAlmostEqual(f.cash_usd.sum(), 180*ETA-10/ETA)

    def test_tuning(self):
        p = np.array([70, 28, 38, 42, 17, 81, 33])
        a,b,v = tune(p)
        self.assertLess(a,b)
        self.assertAlmostEqual(simulate(p, limits=(a,b)).cash_usd.sum(), v)

    def test_reproducibility_and_causality(self):
        p = np.array([30, 50, 25, 16, 20, 90])
        for a,b in zip(fit(p,6),fit(p,6)):
            x = simulate(p,marginal=a)
            y = simulate(p,marginal=b)
            self.assertTrue(x.equals(y))
            z = simulate([30,50,25,16,20,1],marginal=b)
            self.assertTrue(x.iloc[:-1].equals(z.iloc[:-1]))
            self.assertEqual(x.end_mwh.iloc[-1], 0)
