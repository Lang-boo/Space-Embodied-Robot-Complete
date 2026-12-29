"""S29-R rigid link frames. Metres, radians, column vectors, body coordinates."""
from math import cos, hypot, isfinite, sin
from xml.etree import ElementTree

IDENTITY = ((1., 0., 0., 0.), (0., 1., 0., 0.), (0., 0., 1., 0.), (0., 0., 0., 1.))
ZERO = (0., 0., 0.)
XYZ = tuple(row[:3] for row in IDENTITY[:3])
LINKS = ("base_link", *(f"link{i}" for i in range(1, 7)), "gripper_link",
         "gripper_left", "gripper_right", "PAD_TCP_HOLD")


def compose(left, right):
    """T_AC = T_AB @ T_BC."""
    columns = tuple(zip(*right))
    return tuple(tuple(sum(a * b for a, b in zip(row, col, strict=True))
                       for col in columns) for row in left)


def vector(values, size=3):
    v = tuple(map(float, values))
    if len(v) != size or not all(map(isfinite, v)):
        raise ValueError(f"Expected {size} finite coordinates")
    return v


def unit(axis):
    axis = vector(axis)
    length = hypot(*axis)
    if length < 1e-12:
        raise ValueError("Zero joint axis")
    return tuple(x / length for x in axis)


def rotation(axis, angle):
    """Rodrigues formula about a local unit axis."""
    x, y, z = unit(axis)
    if not isfinite(angle):
        raise ValueError("Nonfinite angle")
    c, s = cos(angle), sin(angle)
    d = 1 - c
    return ((c+x*x*d, x*y*d-z*s, x*z*d+y*s, 0.),
            (x*y*d+z*s, c+y*y*d, y*z*d-x*s, 0.),
            (x*z*d-y*s, y*z*d+x*s, c+z*z*d, 0.), IDENTITY[3])


def pose(xyz=ZERO, rpy=ZERO):
    """URDF origin. Translation followed by Rz(yaw) Ry(pitch) Rx(roll)."""
    transform = IDENTITY
    for axis, angle in zip(XYZ, vector(rpy), strict=True):
        if angle:
            transform = compose(rotation(axis, angle), transform)
    shift = (*vector(xyz), 1.)
    return tuple(row[:3] + (shift[i],) for i, row in enumerate(transform))


def origin(element):
    raw = element.find("origin")
    if raw is None:
        return IDENTITY
    return pose(raw.get("xyz", "0 0 0").split(), raw.get("rpy", "0 0 0").split())


def position(transform):
    return tuple(row[3] for row in transform[:3])


class ArmChain:
    """One mount, six revolute joints, one fixed gripper and two independent sliders."""

    def __init__(self, robot, side):
        if side not in ("A", "B"):
            raise ValueError("Select A or B")
        self.prefix = f"arm_{side}__"
        parts = [j for j in robot.findall("joint") if j.get("name", "").startswith(self.prefix)]
        joints = {j.get("name"): j for j in parts}
        if len(joints) != len(parts) or len(parts) != len(LINKS):
            raise ValueError(f"Unexpected joint set for {side}")
        names = ("mount", *(f"joint{i}" for i in range(1, 7)),
                 "gripper_joint", "gripper_joint1", "gripper_joint2", "pad_tcp_hold")
        kinds = ("fixed",) + ("revolute",)*6 + ("fixed", "prismatic", "prismatic", "fixed")
        parents = ("CUBE_R2", *(self.prefix + key for key in LINKS[:8]),
                   self.prefix + "gripper_link", self.prefix + "gripper_link")
        self.edges = []
        self.limits = []
        for name, parent, link, kind in zip(names, parents, LINKS, kinds, strict=True):
            joint = joints[self.prefix + name]
            child = self.prefix + link
            if (joint.get("type") != kind or joint.find("parent") is None or
                    joint.find("parent").get("link") != parent or
                    joint.find("child") is None or joint.find("child").get("link") != child):
                raise ValueError(f"Broken chain at {side}/{name}")
            axis = None
            if kind != "fixed":
                axis_xml, limit = joint.find("axis"), joint.find("limit")
                if axis_xml is None or limit is None:
                    raise ValueError(f"Missing axis or limit at {side}/{name}")
                axis = unit(axis_xml.attrib["xyz"].split())
                lo, hi = vector((limit.attrib["lower"], limit.attrib["upper"]), 2)
                if not lo < hi:
                    raise ValueError("Invalid joint limits")
                self.limits.append((lo, hi))
            self.edges.append((parent, child, origin(joint), axis, kind))

    def link_poses(self, angles_rad, fingers_m):
        angles = vector(angles_rad, 6)
        fingers = vector(fingers_m, 2)
        for q, (lo, hi) in zip(angles + fingers, self.limits, strict=True):
            if not lo - 1e-12 <= q <= hi + 1e-12:
                raise ValueError(f"Joint out of range: {q} outside [{lo}, {hi}]")
        values = iter(angles + fingers)
        result = {"CUBE_R2": IDENTITY}
        for parent, child, mount, axis, kind in self.edges:
            transform = compose(result[parent], mount)
            if kind == "revolute":
                transform = compose(transform, rotation(axis, next(values)))
            elif kind == "prismatic":
                distance = next(values)
                transform = compose(transform, pose(x * distance for x in axis))
            result[child] = transform
        return result

    def points(self, angles_rad, fingers_m):
        """Body-frame origins in LINKS order. Sliders and nominal TCP branch from gripper_link."""
        transforms = self.link_poses(angles_rad, fingers_m)
        return [position(transforms[self.prefix + name]) for name in LINKS]


def read_chains(urdf):
    robot = ElementTree.parse(urdf).getroot()
    return [ArmChain(robot, side) for side in "AB"]
