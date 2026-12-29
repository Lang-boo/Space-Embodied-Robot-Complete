"""Synthetic checks. No flight files, solver, plots, network or third-party packages."""
import math
from pathlib import Path
import sys
import unittest
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import replay
from control.comparison import compare, dominates
from kinematics.arm_chain import ArmChain, LINKS, compose, pose, position, rotation


def robot():
    tree = ET.Element("robot")
    names = ["mount", *(f"joint{i}" for i in range(1, 7)),
             "gripper_joint", "gripper_joint1", "gripper_joint2", "pad_tcp_hold"]
    kinds = ["fixed"] + ["revolute"]*6 + ["fixed", "prismatic", "prismatic", "fixed"]
    for side in "AB":
        prefix = f"arm_{side}__"
        for i, (name, kind) in enumerate(zip(names, kinds)):
            j = ET.SubElement(tree, "joint", name=prefix + name, type=kind)
            parent = "CUBE_R2" if not i else prefix + LINKS[min(i-1, 7)]
            ET.SubElement(j, "parent", link=parent)
            ET.SubElement(j, "child", link=prefix+LINKS[i])
            if i == 0:
                ET.SubElement(j, "origin", xyz="0 -1 0" if side == "A" else "0 1 0")
            if i in (3, 7, 10):
                ET.SubElement(j, "origin", xyz="0.1 0 0")
            if kind != "fixed":
                axis = {2: "0 0 -1", 8: "1 0 0", 9: "-1 0 0"}.get(i, "0 0 1")
                ET.SubElement(j, "axis", xyz=axis)
                ET.SubElement(j, "limit", lower="0" if i > 7 else "-3", upper="2")
    return tree


class Kinematics(unittest.TestCase):
    def test_rpy_and_axis_sign(self):
        q = [0., -math.pi/2, 0., 0., 0., 0.]
        arm = ArmChain(robot(), "A")
        xyz = arm.points(q, [.01, .02])
        for point, y in zip(xyz[7:], (-.8, -.79, -.82, -.7), strict=True):
            self.assertLess(math.dist(point, (0, y, 0)), 1e-12)
        t = compose(pose((1, 2, 3), (math.pi/2, 0, math.pi/2)), pose((0, 0, 1)))
        self.assertLess(math.dist(position(t), (2, 2, 3)), 1e-12)

    def test_mounts_and_fixed_point(self):
        for side, y in zip("AB", (-1, 1)):
            points = ArmChain(robot(), side).points([0]*6, [.01, .02])
            self.assertEqual(points[0], (0., y, 0.))
            self.assertLess(math.dist(points[-1], (.30, y, 0.)), 1e-12)

    def test_invalid_inputs(self):
        arm = ArmChain(robot(), "A")
        for q, f in (([0]*5, [0, 0]), ([0]*6, [-1, 0]), ([math.nan]*6, [0, 0]),
                     ([0]*6, [math.inf, 0]), ([4]*6, [0, 0])):
            with self.assertRaises(ValueError):
                arm.link_poses(q, f)
        with self.assertRaises(ValueError):
            rotation((0, 0, 0), 0.)
        broken = robot()
        broken.find("joint/parent").set("link", "other")
        with self.assertRaises(ValueError):
            ArmChain(broken, "A")

    def test_record_units_and_extremes(self):
        arms = [ArmChain(robot(), side) for side in "AB"]
        r = dict(line=2, t=.1, angles=[0.]*12, rates=[0.]*12, fingers=[12, 13, 14, 15],
                 identity=.3, cycle_start=.1, speed=.5, speed_joint="A2", margin=2., margin_joint="A4")
        later = dict(r, line=3, t=.19, cycle_start=.2, speed=.4, margin=1.)
        result = replay.summarize(1, 13, [r, later], arms)
        self.assertEqual(result["row"]["identity_csv_line"], 2)
        self.assertEqual(result["row"]["cycle_start_time_s"], .19)
        self.assertEqual(result["row"]["speed_csv_line"], 2)
        self.assertEqual(result["row"]["margin_csv_line"], 3)
        self.assertAlmostEqual(result["frames"][2]["points"][0][8][0], .212)
        self.assertAlmostEqual(result["frames"][2]["points"][1][9][0], .185)
        r["angles"][1] = -90
        single = replay.summarize(1, 13, [r], arms)
        self.assertEqual(single["row"]["samples"], 1)
        self.assertAlmostEqual(single["frames"][2]["points"][0][-1][1], -.7)

    def test_output_guards(self):
        here = Path(__file__).resolve().parent
        with self.assertRaises(ValueError):
            replay.export({}, here / "example", here)


class Comparison(unittest.TestCase):
    def test_ties_and_unevaluated_groups(self):
        cases = [dict(case_id=i, batch=b, a=x, z=y, dynamics_status="EVALUATED")
                 for i, b, x, y in (("a", 0, 1, 2), ("b", 0, 2, 1), ("c", 0, 2, 2),
                                    ("d", 0, 1, 2), ("c", 1, 2, 2))]
        cases.append(dict(case_id="e", batch=2, dynamics_status="NOT_RUN"))
        out = compare(cases, group_by=("batch",), objectives=("a", "z"))
        self.assertEqual(out[(0,)]["front"], ["a", "b", "d"])
        self.assertEqual(out[(0,)]["dominated"], ["c"])
        self.assertEqual(out[(1,)]["front"], ["c"])
        self.assertEqual(out[(2,)], dict(excluded=["e"], front=[], dominated=[]))

    def test_invalid_cases(self):
        for left, right in (((), ()), ((1,), (2, 3)), ((1,), (math.nan,))):
            with self.assertRaises(ValueError):
                dominates(left, right)
        row = dict(run=1, case_id="x", x=0, dynamics_status="EVALUATED")
        for records in ([row, row], [dict(row, x="nan")], [dict(row, run="")]):
            with self.assertRaises(ValueError):
                compare(records, group_by=["run"], objectives=["x"])


if __name__ == "__main__":
    unittest.main()
