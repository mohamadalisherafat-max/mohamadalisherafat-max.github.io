import unittest
import numpy as np
from experiment import Dispatch,score


class BatteryTests(unittest.TestCase):
    def test_roundtrip(self):
        env = Dispatch([[10,100]])
        env.reset()
        _,r,done,_,info = env.step([1])
        self.assertAlmostEqual(r,-10/3)
        self.assertFalse(done)
        _,r,done,_,info = env.step([-1])
        self.assertTrue(done)
        self.assertAlmostEqual(r,54.)
        self.assertAlmostEqual(info['soc'],.2)

    def test_shaping(self):
        a,b = Dispatch([[10,20]]),Dispatch([[10,20]],True)
        a.reset()
        b.reset()
        for request in [[.1],[-.2]]:
            x,y = a.step(request),b.step(request)
            self.assertEqual(x[-1],y[-1])
            self.assertGreater(x[1],y[1])

    def test_zero_discharge_and_negative_prices(self):
        cash,soc,flow,limited = score(None,[100,100,-10],(0,40))
        self.assertAlmostEqual(cash,27+10*2/3)
        self.assertAlmostEqual(soc,.8)
        self.assertEqual(limited,3)

    def test_replay(self):
        a = Dispatch([[10,15],[100,80]])
        x,_ = a.reset(seed=5)
        y,_ = a.reset(seed=5)
        np.testing.assert_array_equal(x,y)
