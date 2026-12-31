import unittest
import numpy as np
from scenarios import simulate, dispatch


class Tests(unittest.TestCase):
    def test_paths(self):
        p = np.random.default_rng(1).normal(35,10,160)
        a = simulate(p,27,39)
        b = simulate(p,27,39)
        for key,x in a.items():
            np.testing.assert_array_equal(x,b[key])
            self.assertTrue(np.all(x[:,0]==27))
            self.assertEqual(len(np.unique(x,axis=0)),1000)
            self.assertEqual(x.shape,(1000,39))

    def test_partial_fills(self):
        cash,end = dispatch(np.array([[10,100,100],[100,10,10]]),(20,50))
        np.testing.assert_allclose(cash,[90-5/.9,45-10/.9])
        np.testing.assert_allclose(end,[0,1],atol=1e-10)
