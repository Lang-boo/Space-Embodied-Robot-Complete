"""Display-only meshes. Never substitute reduced triangles for physics inputs."""
from pathlib import Path
from typing import NamedTuple

import numpy as np
from matplotlib.colors import to_rgb
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


class Mesh(NamedTuple):
    vertices: np.ndarray
    faces: np.ndarray


def load_mesh(path, max_faces=2_000_000):
    """Read a binary STL in its native units. S29-R mesh vertices are in metres."""
    path = Path(path)
    dtype = np.dtype([("normal", "<3f4"), ("points", "<f4", (3, 3)), ("attr", "<u2")])
    with path.open("rb") as source:
        header = source.read(84)
        n = int.from_bytes(header[80:84], "little")
        if len(header) != 84 or not 0 < n <= max_faces or path.stat().st_size != 84 + n * dtype.itemsize:
            raise ValueError("Invalid or oversized binary STL")
        triangles = np.fromfile(source, dtype, n)["points"]
    if len(triangles) != n or not np.isfinite(triangles).all():
        raise ValueError("Incomplete or nonfinite triangles")
    vertices, indices = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    return Mesh(vertices.astype(float), indices.reshape(-1, 3))


def decimate_vertex_cluster(mesh, target_faces=20000, max_iter=18):
    """Deterministic vertex-clustering decimation to <= target_faces.
    Returns (vertices, faces) as plain arrays (display use only)."""
    V = np.asarray(mesh.vertices, float)
    F = np.asarray(mesh.faces, np.int64)
    if (target_faces < 1 or max_iter < 1 or V.ndim != 2 or F.ndim != 2 or
            V.shape[1] != 3 or F.shape[1] != 3 or not V.size or not F.size or
            not np.isfinite(V).all() or F.min() < 0 or F.max() >= len(V)):
        raise ValueError("Invalid triangles or face budget")
    if len(F) <= target_faces:
        return Mesh(V.copy(), F.copy())
    diag = float(np.linalg.norm(V.max(axis=0) - V.min(axis=0)))
    if not diag > 0:
        raise ValueError("Mesh has zero extent")
    pitch = diag / 256.0
    for _ in range(max_iter):
        keys = np.floor((V - V.min(axis=0)) / pitch).astype(np.int64)
        # cluster id per vertex
        _, inv = np.unique(keys, axis=0, return_inverse=True)
        inv = inv.ravel()
        # new vertex = mean of cluster members
        n_clusters = int(inv.max()) + 1
        sums = np.zeros((n_clusters, 3))
        counts = np.zeros(n_clusters)
        np.add.at(sums, inv, V)
        np.add.at(counts, inv, 1.0)
        NV = sums / counts[:, None]
        NF = inv[F]
        good = ((NF[:, 0] != NF[:, 1]) & (NF[:, 1] != NF[:, 2])
                & (NF[:, 0] != NF[:, 2]))
        NF = NF[good]
        # dedupe faces (orientation-preserving key)
        NF = np.unique(NF, axis=0)
        if not len(NF):
            break
        tri = NV[NF]
        cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        NF = NF[np.linalg.norm(cross, axis=1) > 0]
        if 0 < len(NF) <= target_faces:
            return Mesh(NV, NF)
        pitch *= 1.5
    return Mesh(NV, NF)


def transform_vf(V, F, T):
    """Apply a 4x4 transform to vertices."""
    T = np.asarray(T, float)
    if T.shape != (4, 4) or not np.isfinite(T).all():
        raise ValueError("Expected a finite 4 by 4 transform")
    Vh = np.asarray(V, float) @ T[:3, :3].T + T[:3, 3]
    return Vh, F


def face_colors(V, F, rgb, alpha=1.0, light=(0.35, -0.5, 0.8),
                shade=(0.45, 1.0)):
    """Two-sided Lambert shading for static and moving meshes."""
    tri = V[F]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(n, axis=1)
    ln[ln == 0] = 1.0
    n = n / ln[:, None]
    L = np.asarray(light, float)
    if not np.isfinite(L).all() or not np.linalg.norm(L):
        raise ValueError("Invalid light direction")
    L = L / np.linalg.norm(L)
    lam = np.abs(n @ L)
    lo, hi = shade
    k = lo + (hi - lo) * lam
    base = np.asarray(to_rgb(rgb))
    out = np.empty((len(F), 4))
    out[:, :3] = np.clip(base[None, :] * k[:, None], 0, 1)
    out[:, 3] = alpha
    return out


def shaded_collection(V, F, color, alpha=1.0, light=(0.35, -0.5, 0.8),
                      shade=(0.45, 1.0), edge=False):
    """Poly3DCollection with simple Lambertian shading of `color`."""
    rgba = face_colors(V, F, color, alpha, light, shade)
    return Poly3DCollection(V[F], facecolors=rgba, edgecolors="k" if edge else "none",
                            linewidths=0.1 if edge else 0.0)


class MeshActor:
    """A posed display mesh whose transform can be updated per frame."""

    def __init__(self, ax, V, F, hexcolor, alpha=1.0):
        self.V0 = np.asarray(V, float)
        self.F = np.asarray(F, np.int64)
        self.rgb = to_rgb(hexcolor)
        self.alpha = alpha
        self.pc = Poly3DCollection(self.V0[self.F],
                                   facecolors=face_colors(self.V0, self.F,
                                                          self.rgb, alpha),
                                   edgecolors="none", linewidths=0.0)
        ax.add_collection3d(self.pc)

    def set_transform(self, T):
        return self.set_vertices(transform_vf(self.V0, self.F, T)[0])

    def set_vertices(self, V):
        V = np.asarray(V, float)
        self.pc.set_verts(V[self.F])
        self.pc.set_facecolor(face_colors(V, self.F, self.rgb, self.alpha))
        return V

    def set_alpha(self, alpha):
        if not 0 <= alpha <= 1:
            raise ValueError("Opacity outside [0, 1]")
        self.alpha = alpha
        self.pc.set_alpha(alpha)


def cylinder_vf(radius, z0, z1, n=48, cap=True):
    """Cylinder about local +Z between z0..z1. Returns (V, F)."""
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ring0 = np.stack([radius * np.cos(th), radius * np.sin(th),
                      np.full(n, float(z0))], axis=1)
    ring1 = np.stack([radius * np.cos(th), radius * np.sin(th),
                      np.full(n, float(z1))], axis=1)
    V = [ring0, ring1]
    F = []
    for i in range(n):
        j = (i + 1) % n
        F.append([i, j, n + j])
        F.append([i, n + j, n + i])
    idx = 2 * n
    if cap:
        V.append(np.array([[0.0, 0.0, z0], [0.0, 0.0, z1]]))
        for i in range(n):
            j = (i + 1) % n
            F.append([idx, j, i])          # bottom cap
            F.append([idx + 1, n + i, n + j])
    return np.vstack(V), np.asarray(F, np.int64)


def cone_vf(apex, axis, half_angle_deg, length, n=40):
    """Open cone from apex along axis. Returns (V, F)."""
    a = np.asarray(axis, float)
    if not np.isfinite(a).all() or not np.linalg.norm(a):
        raise ValueError("Invalid cone axis")
    a = a / np.linalg.norm(a)
    seed = np.array([0.0, 0.0, 1.0]) if abs(a[2]) < 0.9 else np.array([0.0, 1.0, 0.0])
    u = np.cross(a, seed)
    u /= np.linalg.norm(u)
    v = np.cross(a, u)
    r = length * np.tan(np.deg2rad(half_angle_deg))
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rim = (np.asarray(apex, float) + length * a
           + r * (np.cos(th)[:, None] * u + np.sin(th)[:, None] * v))
    V = np.vstack([np.asarray(apex, float)[None, :], rim])
    F = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
    return V, np.asarray(F, np.int64)


def box_vf(center, dims):
    """Axis-aligned box. Returns (V, F)."""
    c = np.asarray(center, float)
    d = np.asarray(dims, float) / 2.0
    sgn = np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1)
                    for sz in (-1, 1)], float)
    V = c + sgn * d
    F = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5],
                  [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6],
                  [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]], np.int64)
    return V, F
