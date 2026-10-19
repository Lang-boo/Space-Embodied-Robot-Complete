"""View or render saved Chrono results without re-running the physics solver."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np
import mujoco

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from contracts import PACKAGE
from mujoco_scene import build_visualization_model, apply_frame, append_panels, configure_camera


def load_run(folder):
    record = json.loads((folder/"run.json").read_text(encoding="utf-8"))
    if hashlib.sha256((folder/"trajectory.npz").read_bytes()).hexdigest() != record["trajectory_sha256"]:
        raise ValueError("TRAJECTORY_HASH_MISMATCH")
    with np.load(folder/"trajectory.npz", allow_pickle=False) as archive:
        trajectory = {key: archive[key] for key in archive.files}
    if not all(np.isfinite(a).all() for a in trajectory.values()):
        raise ValueError("NONFINITE_REPLAY_STATE")
    return record, trajectory


def render(folder, record, trajectory, scale, speed):
    from PIL import Image, ImageDraw, ImageFont
    model, _ = build_visualization_model(record["contract"])
    data = mujoco.MjData(model)
    camera = mujoco.MjvCamera()
    configure_camera(camera)
    fontfile = Path("C:/Windows/Fonts/msyh.ttc")
    font = ImageFont.truetype(str(fontfile), 18) if fontfile.exists() else ImageFont.load_default()
    titlefont = ImageFont.truetype(str(fontfile), 26) if fontfile.exists() else font
    frames, fps = [], 20
    times = trajectory["time_s"]
    indices = np.linspace(0, len(times)-1, max(2, round(times[-1]/speed*fps)), dtype=int)
    peak = int(np.argmax(np.abs(trajectory["panel_displacement_local_m"][:, :, :, 2]).max(axis=(1, 2))))
    with mujoco.Renderer(model, height=680, width=960, max_geom=10000) as renderer:
        def frame(i):
            apply_frame(model, data, trajectory, i)
            renderer.update_scene(data, camera=camera)
            append_panels(renderer.scene, trajectory, i, scale)
            im = Image.fromarray(renderer.render())
            draw = ImageDraw.Draw(im)
            draw.rectangle((0, 0, 960, 102), fill=(13, 19, 33))
            draw.text((26, 16), "Chrono ANCF + MuJoCo | 航天器刚柔耦合", font=titlefont, fill=(235, 242, 255))
            draw.text((26, 63), f"实际求解结果   ·   帆板形变显示 ×{scale:g}   ·   回放速度 {speed:g}×", font=font, fill=(120, 191, 244))
            left, right = [trajectory["panel_displacement_local_m"][i, side, ids, 2].mean()*1000
                           for side, ids in enumerate(trajectory["tip_indices"])]
            draw.rectangle((0, 588, 960, 680), fill=(13, 19, 33))
            draw.text((26, 601), f"t = {times[i]:.3f} s     左翼端 {left:+.3f} mm     右翼端 {right:+.3f} mm", font=font, fill=(232, 239, 249))
            draw.text((26, 637), "舱体与简化机械臂合为一刚体 · 无外力自由响应 · 参数待标定", font=font, fill=(163, 174, 194))
            return im
        frame(peak).save(folder/"preview.png")
        for i in indices:
            frames.append(frame(int(i)).convert("P", palette=Image.Palette.ADAPTIVE, colors=128))
    frames[0].save(folder/"replay.gif", save_all=True, append_images=frames[1:], duration=round(1000/fps), loop=0)
    (folder/"render.json").write_text(json.dumps({"deformation_display_scale": scale, "speed": speed,
        "mujoco": mujoco.__version__, "physics_owner": "Chrono", "preview_frame_index": peak,
        "frame_count": len(frames)}, indent=2)+"\n", encoding="utf-8")
    print(f"Rendered {folder/'preview.png'} and {folder/'replay.gif'}", flush=True)


def view(record, trajectory, scale, speed, seconds=None):
    import mujoco.viewer
    model, _ = build_visualization_model(record["contract"])
    data = mujoco.MjData(model)
    times = trajectory["time_s"]
    print(f"Chrono replay; deformation x{scale:g}; speed {speed:g}x. Close viewer to stop.", flush=True)
    controls = {"paused": False, "scale": scale, "restart": False}
    def on_key(key):
        if key == 32:
            controls["paused"] = not controls["paused"]
        elif key in (ord("R"), ord("r")):
            controls["restart"] = True
        elif key == ord("1"):
            controls["scale"] = 1.0
        elif key == ord("2"):
            controls["scale"] = scale
    with mujoco.viewer.launch_passive(model, data, key_callback=on_key,
                                      show_left_ui=False, show_right_ui=False) as viewer:
        configure_camera(viewer.cam)
        started = previous = time.perf_counter()
        replay_time = 0.0
        while viewer.is_running():
            wall = time.perf_counter()
            if seconds is not None and wall-started >= seconds:
                break
            if not controls["paused"]:
                replay_time += (wall-previous)*speed
            previous = wall
            if controls["restart"]:
                replay_time, controls["restart"] = 0.0, False
            t = replay_time % times[-1]
            index = min(int(np.searchsorted(times, t)), len(times)-1)
            with viewer.lock():
                apply_frame(model, data, trajectory, index)
                viewer.user_scn.ngeom = 0
                append_panels(viewer.user_scn, trajectory, index, controls["scale"])
            viewer.set_texts((None, None,
                f"Chrono ANCF | t={times[index]:.3f}s\nDeformation x{controls['scale']:g} | speed {speed:g}x | PROVISIONAL",
                "Space: pause | R: restart\n1: true scale | 2: amplified"))
            viewer.sync()
            time.sleep(max(0, 1/60-(time.perf_counter()-wall)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, default=PACKAGE/"results"/"library_20261019")
    parser.add_argument("--render", action="store_true", help="Write PNG/GIF, without opening a window")
    parser.add_argument("--scale", type=float)
    parser.add_argument("--speed", type=float, default=0.25)
    parser.add_argument("--seconds", type=float, help="Automatically close the interactive viewer after this many seconds")
    args = parser.parse_args()
    record, trajectory = load_run(args.run)
    scale = args.scale if args.scale is not None else record["contract"]["demo"]["deformation_display_scale"]
    if not np.isfinite([scale, args.speed]).all() or min(scale, args.speed) <= 0:
        parser.error("scale and speed must be finite and positive")
    if args.render:
        render(args.run, record, trajectory, scale, args.speed)
    else:
        view(record, trajectory, scale, args.speed, args.seconds)


if __name__ == "__main__":
    main()
