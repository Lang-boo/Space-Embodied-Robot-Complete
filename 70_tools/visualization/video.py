"""Optional figure recording. Configure ffmpeg and ffprobe on PATH for MP4."""
import json
import math
from pathlib import Path
import shutil
import subprocess

from matplotlib import pyplot as plt
from matplotlib.animation import FFMpegWriter
import numpy as np


def make_fig(width_px=1280, height_px=720, dpi=100, facecolor="white"):
    fig = plt.figure(figsize=(width_px / dpi, height_px / dpi), dpi=dpi)
    fig.patch.set_facecolor(facecolor)
    return fig


def add_provenance(fig, sources, revision, scenario_hash=None, extra=None):
    """Label the source and revision on the whole figure."""
    txt = f"{revision} | data: {', '.join(sources)}"
    if scenario_hash:
        txt += f" | scenario_hash {scenario_hash}"
    if extra:
        txt += f" | {extra}"
    return fig.text(0.995, 0.004, txt, ha="right", va="bottom", fontsize=6.0,
                    color="#555555", family="monospace", zorder=100)


def add_watermark(fig, text="SAMPLED REPLAY", alpha=0.16,
                  fontsize=30, color="#7d0000"):
    """Add a diagnostic watermark to the figure."""
    return fig.text(0.5, 0.52, text, ha="center", va="center",
                    fontsize=fontsize, color=color, alpha=alpha,
                    rotation=22, fontweight="bold", zorder=99)


def check_nonblank(fig, min_std=10.0):
    fig.canvas.draw()
    buf = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].astype(float)
    return float(buf.std()) >= min_std, float(buf.std())


def render_video(path, fig, n_frames, draw_frame, fps=24, crf=21):
    """Render n_frames via draw_frame(k) into an H.264 mp4."""
    path = Path(path)
    if path.exists() or path.is_symlink():
        raise FileExistsError(path)
    if path.suffix.lower() != ".mp4" or n_frames <= 0 or fps <= 0:
        raise ValueError("Expected a new MP4 with positive frame count and frame rate")
    if not FFMpegWriter.isAvailable():
        raise FileNotFoundError("ffmpeg is required for MP4 export")
    writer = FFMpegWriter(fps=fps, codec="libx264",
                          extra_args=["-pix_fmt", "yuv420p", "-crf", str(crf),
                                      "-preset", "medium"])
    with writer.saving(fig, path, fig.dpi):
        for k in range(n_frames):
            draw_frame(k)
            if k == 0:
                ok, std = check_nonblank(fig)
                if not ok:
                    raise RuntimeError(f"first frame blank (std={std:.1f}): {path}")
            writer.grab_frame()
    return path


def video_info(path):
    """(duration_s, size_MB, width, height) via ffprobe."""
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise FileNotFoundError("ffprobe is required for metadata")
    out = subprocess.run(
        [ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height:format=duration,size", "-of", "json", str(Path(path).resolve())],
        capture_output=True, text=True, check=True, timeout=60)
    d = json.loads(out.stdout)
    return (float(d["format"]["duration"]),
            int(d["format"]["size"]) / 1e6,
            int(d["streams"][0]["width"]), int(d["streams"][0]["height"]))


def kf_row(video, frame, t, qty, anim, csvv, source, tol=0.0, note=""):
    """Compare a displayed value with the corresponding source field."""
    if not math.isfinite(tol) or tol < 0:
        raise ValueError("Invalid comparison tolerance")
    if isinstance(anim, str) or isinstance(csvv, str):
        diff = "" if str(anim) == str(csvv) else "STR_MISMATCH"
        match = str(anim) == str(csvv)
    else:
        if not all(math.isfinite(float(x)) for x in (anim, csvv)):
            raise ValueError("Nonfinite sample")
        diff = abs(float(anim) - float(csvv))
        match = diff <= tol
    return {"video": video, "frame_index": frame, "video_time_s": round(t, 3),
            "quantity": qty, "anim_value": anim, "csv_value": csvv,
            "abs_diff": diff, "tolerance": tol, "match": bool(match),
            "source": source, "note": note}
