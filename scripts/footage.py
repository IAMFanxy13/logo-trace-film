"""Read local stills or constant-frame-rate footage and lock it to the canvas."""
from pathlib import Path

import cv2
import numpy as np

from geometry import fit, follow, margin


def local(root, name):
    path = (Path(root) / name).resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    return path


def image(path, mode=cv2.IMREAD_COLOR):
    frame = cv2.imdecode(np.fromfile(path, dtype=np.uint8), mode)
    if frame is None:
        raise ValueError(f"Cannot decode {path.name}")
    return frame


def frames(path, offset, count, fps):
    if path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".bmp"):
        still = image(path)
        for _ in range(count):
            yield still
        return

    if path.suffix.lower() not in (".mp4", ".mov", ".mkv", ".avi", ".webm"):
        raise ValueError(f"Use a local image or video file for {path.name}")
    cap = cv2.VideoCapture(str(path))
    try:
        rate = cap.get(cv2.CAP_PROP_FPS)
        if not cap.isOpened() or rate <= 0:
            raise ValueError(f"Cannot read video {path.name}")
        first = round(offset * rate)
        if first:
            cap.set(cv2.CAP_PROP_POS_FRAMES, first)
        current = -1
        for i in range(count):
            wanted = round(i * rate / fps)
            while current < wanted:
                valid, frame = cap.read()
                if not valid:
                    raise ValueError(f"{path.name} ends before source frame {first + wanted}")
                current += 1
            yield frame
    finally:
        cap.release()


def interpolate(keys, t):
    if t <= keys[0][0]:
        return np.array(keys[0][1], dtype=float)
    for (a, left), (b, right) in zip(keys, keys[1:]):
        if t <= b:
            u = (t - a) / (b - a)
            return (1 - u) * np.array(left) + u * np.array(right)
    return np.array(keys[-1][1], dtype=float)


def registered(root, shot, count, fps, size, scale, stats, check=False):
    path = local(root, shot["file"])
    keys = shot.get("keys")
    auto = shot.get("track", False)
    if keys and (auto or any(a[0] >= b[0] for a, b in zip(keys, keys[1:]))):
        raise ValueError("Give increasing keys in shot seconds, with tracking off")
    source = None if keys else np.asarray(shot["from"], dtype=float)
    dst = np.asarray(shot["to"], dtype=float) * scale
    stats.update(frames=count, max_error=0.0, min_margin=float("inf"))
    previous = None
    for i, frame in enumerate(frames(path, shot.get("in", 0), count, fps)):
        try:
            if keys:
                source = interpolate(keys, i / fps)
            if auto:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                if previous is not None:
                    source = follow(previous, gray, source)
                previous = gray
            matrix, error = fit(source, dst)
            room = margin(matrix, frame.shape[1::-1], size)
            stats["max_error"] = max(stats["max_error"], error / scale)
            stats["min_margin"] = min(stats["min_margin"], room)
            if room < -1e-5:
                raise ValueError(f"Uncovered frame edge ({room:.2f} source px). Reframe or change shot")
            if error / scale > shot.get("tolerance", 3):
                raise ValueError(f"Landmarks disagree by {error / scale:.2f} design px. Check framing")
        except ValueError as exc:
            raise ValueError(f"{path.name} +{i / fps:.3f}s: {exc}") from exc
        yield None if check else cv2.warpAffine(frame, matrix, size, flags=cv2.INTER_LINEAR)
