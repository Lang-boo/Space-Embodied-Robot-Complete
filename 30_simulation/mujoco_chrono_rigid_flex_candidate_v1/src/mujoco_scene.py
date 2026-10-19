"""MuJoCo display of Chrono states. No mj_step and no second dynamics solver."""
from __future__ import annotations

import numpy as np
if __package__:
    from .contracts import load_contract, validate_contract
    from .geometry import rotation_matrix
else:
    from contracts import load_contract, validate_contract
    from geometry import rotation_matrix


def build_visualization_model(contract=None):
    import mujoco
    contract = load_contract() if contract is None else contract
    validate_contract(contract)
    assembly = contract["spacecraft_rigid_assembly"]
    arm = assembly["arm_bar"]
    arm_top = assembly["bus_size_m"][2]/2 + arm["length_m"]
    bus = " ".join(str(x/2) for x in assembly["bus_size_m"])
    inertia = " ".join(map(str, assembly["inertia_diag_kg_m2"]))
    xml = f"""
<mujoco model="Chrono ANCF spacecraft replay">
  <option gravity="0 0 0"/>
  <visual>
    <global offwidth="1000" offheight="760"/>
    <headlight ambient="0.45 0.45 0.50" diffuse="0.7 0.7 0.7" specular="0.2 0.2 0.2"/>
  </visual>
  <asset>
    <texture name="sky" type="skybox" builtin="gradient" rgb1="0.07 0.09 0.15" rgb2="0.015 0.02 0.04" width="512" height="512"/>
  </asset>
  <default><geom contype="0" conaffinity="0"/></default>
  <worldbody>
    <light pos="1 -2 3" dir="-0.2 0.3 -1"/>
    <body name="spacecraft_rigid_assembly">
      <freejoint name="spacecraft_free"/>
      <inertial pos="0 0 0" mass="{assembly['mass_kg']}" diaginertia="{inertia}"/>
      <geom name="bus_visual" type="box" size="{bus}" rgba="0.67 0.72 0.79 1"/>
      <geom type="box" pos="0 -0.112 0" size="0.125 0.003 0.073" rgba="0.20 0.25 0.32 1"/>
      <geom name="arm_visual" type="capsule" fromto="0 0 {assembly['bus_size_m'][2]/2} 0 0 {arm_top}" size="{arm['radius_m']}" rgba="0.93 0.58 0.17 1"/>
      <geom type="sphere" pos="0 0 {arm_top}" size="0.055" rgba="0.70 0.73 0.77 1"/>
      <geom type="cylinder" pos="0 0 0.135" size="0.065 0.035" rgba="0.30 0.34 0.40 1"/>
    </body>
  </worldbody>
</mujoco>"""
    return mujoco.MjModel.from_xml_string(xml), contract


def apply_frame(model, data, trajectory, index):
    import mujoco
    data.qpos[:3] = trajectory["body_position_m"][index]
    data.qpos[3:7] = trajectory["body_quaternion_wxyz"][index]
    data.time = float(trajectory["time_s"][index])
    mujoco.mj_forward(model, data)


def display_nodes(trajectory, index, scale):
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("Display scale must be finite and positive")
    rotation = rotation_matrix(trajectory["body_quaternion_wxyz"][index])
    local = trajectory["reference_nodes_m"] + scale*trajectory["panel_displacement_local_m"][index]
    return local @ rotation.T + trajectory["body_position_m"][index]


def append_panels(scene, trajectory, index, scale):
    """Split arbitrary triangles into right triangles with orthogonal frames.

    MuJoCo mjGEOM_TRIANGLE vertices: (0,0,0), (size.x,0,0), (0,size.y,0).
    """
    import mujoco as mj
    def alloc(kind, size, pos, mat, color):
        if scene.ngeom >= scene.maxgeom:
            raise RuntimeError("MUJOCO_VISUAL_SCENE_CAPACITY_EXCEEDED")
        geom = scene.geoms[scene.ngeom]
        mj.mjv_initGeom(geom, kind, np.asarray(size, dtype=float), np.asarray(pos, dtype=float),
                       np.asarray(mat, dtype=float).reshape(9), np.asarray(color, dtype=np.float32))
        geom.category = mj.mjtCatBit.mjCAT_DECOR
        geom.specular = 0.25
        scene.ngeom += 1
        return geom

    def triangle(vertices, color):
        a, b, c = vertices
        normal = np.cross(b-a, c-a)
        edges = [(a, b, c), (b, c, a), (c, a, b)]
        a, b, c = max(edges, key=lambda e: np.linalg.norm(e[1]-e[0]))
        ex = (b-a)/np.linalg.norm(b-a)
        p = a + ex*np.dot(c-a, ex)
        height = np.linalg.norm(c-p)
        if height < 1e-12:
            return
        ey = (c-p)/height
        for endpoint in (a, b):
            width = np.linalg.norm(endpoint-p)
            if width < 1e-12:
                continue
            ux = (endpoint-p)/width
            u, v, sx, sy = ux, ey, width, height
            if np.dot(np.cross(u, v), normal) < 0:
                u, v, sx, sy = v, u, sy, sx
            mat = np.column_stack((u, v, np.cross(u, v)))
            alloc(mj.mjtGeom.mjGEOM_TRIANGLE, [sx, sy, 1], p, mat, color)

    for side, nodes in enumerate(display_nodes(trajectory, index, scale)):
        edges = set()
        for cell, q in enumerate(trajectory["quads"]):
            color = [0.055, 0.19+0.035*(cell % 2), 0.51+0.05*side, 1]
            triangle(nodes[q[[0, 1, 2]]], color)
            triangle(nodes[q[[0, 2, 3]]], color)
            for a, b in zip(q, np.roll(q, -1)):
                edges.add(tuple(sorted((int(a), int(b)))))
        for a, b in edges:
            geom = alloc(mj.mjtGeom.mjGEOM_CAPSULE, [1, 1, 1], [0, 0, 0], np.eye(3), [0.43, 0.66, 0.85, 1])
            mj.mjv_connector(geom, mj.mjtGeom.mjGEOM_CAPSULE, 0.0012, nodes[a], nodes[b])


def configure_camera(camera):
    camera.lookat[:] = [0, 0, 0.34]
    camera.distance = 2.75
    camera.azimuth = 138
    camera.elevation = -22
