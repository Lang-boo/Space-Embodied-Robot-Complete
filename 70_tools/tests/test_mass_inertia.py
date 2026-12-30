"""Unit tests for S29-R zero-dependency mass, CoM, and inertia solver."""
from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import mass_inertia_calculator as mic  # noqa: E402


class TestMassInertiaCalculator(unittest.TestCase):
    def test_self_test_and_reference29_agreement(self):
        report = mic.run_self_test()
        self.assertEqual(report["self_test"], "pass")
        self.assertEqual(report["verified_parameter_files"], 13)
        self.assertLess(report["max_link_inertia_diff_kgm2"], 1e-10)
        self.assertLess(report["o01_max_com_diff_mm"], 1e-9)
        self.assertLess(report["o01_max_tensor_diff_kgm2"], 1e-9)
        self.assertLess(report["svc00_harness_com_delta_mm"], 0.05)
        self.assertLess(report["svc00_harness_principal_rel_delta"], 0.0005)

    def test_subsystem_mass_sum_and_triangle_inequality(self):
        for tier, expected_total in (("PREDICTED", 68.41369504356356), ("BASIC", 59.50278298583939)):
            res = mic.evaluate_configuration(
                mic.resolve_model_dir(),
                tier=tier,
                pose_name="SVC00",
                fingers_mm=(17.02753138855571,) * 4,
            )
            whole = res["whole_spacecraft"]
            subs = res["subsystems"]
            sum_sub = (
                subs["spacecraft_bus"]["m_kg"]
                + subs["arm_A"]["m_kg"]
                + subs["arm_B"]["m_kg"]
            )
            self.assertAlmostEqual(whole["m_kg"], expected_total, places=9)
            self.assertAlmostEqual(whole["m_kg"], sum_sub, places=12)

            i1, i2, i3 = whole["principal_kgm2"]
            self.assertGreater(i1, 0.0)
            self.assertLessEqual(i1, i2)
            self.assertLessEqual(i2, i3)
            # Rigid-body triangle inequality: I1 + I2 >= I3
            self.assertGreater(i1 + i2, i3)

            # Trace invariance between body-frame tensor and principal inertias
            trace_body = sum(whole["ixx_iyy_izz_kgm2"])
            trace_principal = i1 + i2 + i3
            self.assertAlmostEqual(trace_body, trace_principal, places=11)

    def test_all_recorded_poses_and_custom_angles(self):
        mdir = mic.resolve_model_dir()
        poses = mic.load_poses_table(mdir)
        self.assertEqual(len(poses), 10)
        for pose_name in poses:
            res = mic.evaluate_configuration(mdir, tier="PREDICTED", pose_name=pose_name)
            w = res["whole_spacecraft"]
            self.assertTrue(all(math.isfinite(x) for x in w["com_mm"]))
            self.assertTrue(all(p > 0.0 for p in w["principal_kgm2"]))

        custom = mic.evaluate_configuration(
            mdir,
            tier="PREDICTED",
            angles_deg=(0.0, -90.0, -45.0, 0.0, 0.0, 0.0, 0.0, -90.0, -45.0, 0.0, 0.0, 0.0),
            fingers_mm=(10.0, 10.0, 10.0, 10.0),
        )
        # Bilateral symmetric angles -> Y CoM stays near the Y = 200 mm symmetry plane (~206-208 mm)
        self.assertAlmostEqual(custom["whole_spacecraft"]["com_mm"][1], 206.3, delta=5.0)


if __name__ == "__main__":
    unittest.main()
