import unittest
from gymnasium.utils.env_checker import check_env
from gymnasium.error import ResetNeeded
from battery_env import BatteryArbitrageEnv
from evaluate import rollout


class Tests(unittest.TestCase):
    def test_api(self):
        check_env(BatteryArbitrageEnv([30,20,10]), skip_render_check=True)

    def test_partial_trade(self):
        env = BatteryArbitrageEnv([10,100], R_max=.045)
        env.reset()
        self.assertAlmostEqual(env.step([.1])[1], -.5)
        obs, cash, done, _, _ = env.step([-.1])
        self.assertAlmostEqual(cash, 4.05)
        self.assertAlmostEqual(obs[0], 0)
        self.assertTrue(done)
        with self.assertRaises(ResetNeeded):
            env.step([0])

    def test_boundaries(self):
        for initial, request in [(0, -.1), (1, .1)]:
            env = BatteryArbitrageEnv([50], initial_mwh=initial)
            env.reset()
            self.assertEqual(env.step([request])[1], 0)

    def test_negative_price_and_power_cap(self):
        env = BatteryArbitrageEnv([-20], dt=.25)
        env.reset()
        self.assertAlmostEqual(env.step([1])[1], .5)
        self.assertAlmostEqual(env.R, .0225)

    def test_seed(self):
        self.assertTrue(rollout(range(10), seed=42).equals(rollout(range(10), seed=42)))
