"""Reference mesh and exact volume quadrature for initially flat 3423 shells."""
from __future__ import annotations

import numpy as np


def wing_geometry(contract, side):
    wing = contract["solar_wings"]
    nx, ny = wing["mesh"]["chord_elements"], wing["mesh"]["span_elements"]
    half_bus = contract["spacecraft_rigid_assembly"]["bus_size_m"][1] / 2
    span, chord = wing["span_m"], wing["chord_m"]
    # Both wings use increasing global x,y and CCW connectivity: positive Jacobians.
    y0 = half_bus if side == "left" else -half_bus - span
    points = np.array([(x, y, 0.0) for y in np.linspace(y0, y0 + span, ny + 1)
                       for x in np.linspace(-chord / 2, chord / 2, nx + 1)])
    quads = np.array([(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i)
                      for j in range(ny) for i in range(nx)], dtype=int)
    root_row, tip_row = (0, ny) if side == "left" else (ny, 0)
    roots = np.arange(root_row*(nx+1), (root_row+1)*(nx+1))
    tips = np.arange(tip_row*(nx+1), (tip_row+1)*(nx+1))
    return points, quads, roots, tips


def shell_quadrature(thickness):
    """8 Gauss points; exact consistent mass, including director inertia.

    r(u,v,z) = sum N_i(u,v) * (position_i + z * director_i).
    Matches Chrono 10.0.0 ChElementShellANCF_3423::ShapeFunctions.
    Each point carries one eighth of the element's reference mass.
    """
    g = 1 / np.sqrt(3)
    shape = []
    for u in (-g, g):
        for v in (-g, g):
            n = np.array([(1-u)*(1-v), (1+u)*(1-v), (1+u)*(1+v), (1-u)*(1+v)]) / 4
            for z in (-g*thickness/2, g*thickness/2):
                row = np.empty(8)
                row[0::2], row[1::2] = n, z*n
                shape.append(row)
    return np.array(shape)


def rotation_matrix(q):
    w, x, y, z = np.asarray(q, dtype=float)
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
