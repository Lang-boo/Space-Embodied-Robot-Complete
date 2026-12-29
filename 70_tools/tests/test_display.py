"""Checks for optional display modules. No external asset or video encoder required."""
import importlib.util
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
AVAILABLE = all(importlib.util.find_spec(name) is not None for name in ("numpy", "matplotlib"))
if AVAILABLE:
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    import numpy as np
    from visualization import frames, mesh, video


@unittest.skipUnless(AVAILABLE, "Optional NumPy and Matplotlib")
class Display(unittest.TestCase):
    def test_binary_stl(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "triangle.stl"
            path.write_bytes(bytes(80) + struct.pack("<I12fH", 1, 0, 0, 1, 0, 0, 0,
                                                     1, 0, 0, 0, 1, 0, 0))
            vertices, faces = mesh.load_mesh(path)
            self.assertEqual(faces.shape, (1, 3))
            self.assertEqual(vertices.shape, (3, 3))
            np.testing.assert_array_equal(vertices[faces[0]], [[0, 0, 0], [1, 0, 0], [0, 1, 0]])
            path.write_bytes(bytes(82))
            with self.assertRaises(ValueError):
                mesh.load_mesh(path)

    def test_mesh(self):
        cylinder = mesh.Mesh(*mesh.cylinder_vf(.02, 0, .4, 120))
        v, f = mesh.decimate_vertex_cluster(cylinder, 150)
        self.assertTrue(0 < len(f) <= 150)
        self.assertEqual(mesh.face_colors(v, f, "#1279aa").shape, (len(f), 4))
        with self.assertRaises(ValueError):
            mesh.face_colors(v, f, "r", light=(0, 0, 0))
        with self.assertRaises(ValueError):
            mesh.decimate_vertex_cluster(cylinder, 0)
        with self.assertRaises(ValueError):
            mesh.cone_vf((0, 0, 0), (0, 0, 0), 20, 1)

    def test_figure(self):
        fig = video.make_fig(600, 450)
        self.addCleanup(plt.close, fig)
        ax = fig.add_subplot(projection="3d")
        v, f = mesh.box_vf((0, 0, 0), (.06, .06, .06))
        actor = mesh.MeshActor(ax, v, f, "#2a6db3")
        transform = np.eye(4)
        transform[0, 3] = .14
        actor.set_alpha(.9)
        vertices = actor.set_transform(transform)
        np.testing.assert_allclose(vertices - v, np.tile([.14, 0., 0.], (len(v), 1)))
        ax.add_collection3d(mesh.shaded_collection(v, f, "#13665b"))
        frames.draw_triad(ax, transform, frames.axis_length_for(.2), "link")
        frames.draw_com_marker(ax, (.07, .04, .02), 20, label="CoM")
        frames.draw_scale_bar(ax, (0, -.07, 0), .05, tick=.003)
        frames.set_equal_aspect(ax, np.vstack((vertices, v)), pad=.5)
        video.add_provenance(fig, ["synthetic"], "test")
        video.add_watermark(fig, "TEST")
        self.assertTrue(video.check_nonblank(fig)[0])

    def test_single_frame(self):
        self.assertTrue(video.kf_row("test", 0, .1, "sample", 4, 4, "synthetic")["match"])
        self.assertFalse(video.kf_row("test", 1, .2, "sample", 3, 4, "synthetic")["match"])
        with self.assertRaises(ValueError):
            video.kf_row("test", 0, .1, "sample", float("nan"), 4, "synthetic")
