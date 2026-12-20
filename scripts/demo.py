"""An original oscilloscope and dial study. No external assets or downloads."""
import json
from pathlib import Path

import cv2
import numpy as np

from geometry import Stroke, mask

SIZE = (960, 540)
PAD = np.array([120, 90])
SOURCE = (1200, 720)
CENTER = (600, 360)
WAVE = "M254 270 H352 C410 270 397 182 438 182 C480 182 480 358 522 358 C563 358 550 270 608 270 H706"
BACK = "M480 126 A144 144 0 0 0 480 414"
FRONT = "M480 414 A144 144 0 0 0 480 126"


def line(d, start, end, gap=0, width=4):
    return {"d": d, "time": [start, end], "gap": gap, "width": width}


def ink(specs):
    return mask([Stroke(s, 1) for s in specs], 10, SIZE)


def save(path, frame):
    cv2.imencode(".png", frame)[1].tofile(path)


def scope():
    w, h = SOURCE
    y, x = np.ogrid[:h, :w]
    r = np.hypot((x - 570) / 620, (y - 340) / 430)
    field = np.clip(1 - r * .75, 0, 1)
    screen = np.array([22, 13, 5]) + field[:, :, None] * [57, 51, 6]
    major = (x % 60 == 0) | (y % 60 == 0)
    minor = (x % 12 == 0) & (y % 12 == 0)
    screen[major] += [19, 18, 6]
    screen[minor] += [40, 32, 9]
    screen[::3] *= .86
    pulse = np.zeros((h, w), np.uint8)
    pulse[90:630, 120:1080] = ink([line(WAVE, 0, 1, width=7)])
    cv2.line(pulse, (0, 360), (374, 360), 255, 3)
    cv2.line(pulse, (826, 360), (w, 360), 255, 3)
    glow = cv2.GaussianBlur(pulse, (0, 0), 11)
    screen += (pulse * .45 + glow * 1.2)[:, :, None] * [1, .97, .08]
    for dx in (-420, 420):
        for dy in (-210, 210):
            p = (600 + dx, 360 + dy)
            cv2.drawMarker(screen, p, (165, 154, 44), cv2.MARKER_CROSS, 21, 2)
    return np.clip(screen, 0, 255).astype(np.uint8)


def polar(angle, radius):
    return tuple(np.rint(np.array(CENTER) + radius * np.array([np.cos(angle), np.sin(angle)])).astype(int))


def dial():
    y, x = np.ogrid[-360:360, -600:600]
    r, a = np.hypot(x, y), np.arctan2(y, x)
    shine = (.5 + .5 * np.cos(a * 2 - .65)) ** 5
    bands = np.where((r > 139) & (r < 151), 1, .12)
    bands += np.where((r > 230) & (r < 266), .38, 0)
    bands += np.where((r > 304) & (r < 394), .17, 0)
    level = (bands * (.43 + .47 * shine) + .02 * np.sin(r * 2.2))[:, :, None]
    plate = np.array([20, 12, 12]) + level * [68, 154, 248]
    plate = np.clip(plate, 0, 255).astype(np.uint8)
    for radius in (96, 126, 144, 164, 228, 267, 301, 391, 424):
        color = (91, 163, 244) if radius == 144 else (48, 80, 129)
        cv2.circle(plate, CENTER, radius, color, 2 if radius == 144 else 1, cv2.LINE_AA)
    for i, theta in enumerate(np.arange(180) * np.pi / 90):
        major = i % 5 == 0
        cv2.line(plate, polar(theta, 173), polar(theta, 205 if major else 184),
                 (92, 148, 210) if major else (63, 80, 118), 2 if major else 1, cv2.LINE_AA)
        cv2.line(plate, polar(theta, 402), polar(theta, 418 if major else 409),
                 (65, 95, 155), 1, cv2.LINE_AA)
    return plate


def build(directory, encode):
    root = Path(directory)
    if root.exists() and any(root.iterdir()):
        raise ValueError("Use an empty demo directory to keep existing files intact")
    root.mkdir(parents=True, exist_ok=True)
    fps = 24
    steps = 54
    base = scope()
    targets = np.array([[254, 270], [438, 182], [522, 358], [706, 270]])
    keys = []
    for i, delta in ((0, [-36, 18]), (steps - 1, [35, -16])):
        keys.append([i / fps, (targets + PAD + delta).tolist()])

    def moving():
        for i in range(steps):
            t = i / (steps - 1)
            shift = np.array([[1, 0, -36 + t * 71], [0, 1, 18 - t * 34]])
            screen = cv2.warpAffine(base, shift, SOURCE)
            scan = np.exp(-((np.arange(1200) - 1200 * t) / 65) ** 2)
            yield cv2.add(screen, np.broadcast_to(
                (scan[:, None] * [50, 46, 9]).astype(np.uint8), screen.shape))

    encode(moving(), root / "scope.mp4", SOURCE, fps, steps)
    save(root / "dial.png", dial())
    strokes = [line(BACK, 2.25, 3.45), line(WAVE, .16, 2.17, 7), line(FRONT, 3.45, 4.65, 7)]
    strokes[2]["crossings"] = [[624, 270, 24]]
    emblem = np.zeros((540, 960, 4), dtype=np.uint8)
    emblem[:, :, :3] = (242, 225, 57)
    emblem[ink([strokes[0], strokes[2]]) > 0, :3] = (47, 119, 255)
    emblem[:, :, 3] = ink(strokes)
    save(root / "mark.png", emblem)
    anchors = np.array([[480, 126], [336, 270], [480, 414], [624, 270]])
    values = []
    for t in (0, 1, 2, 3, 4):
        rotation = cv2.getRotationMatrix2D((480, 270), 4 * (t - 2), 1)
        coords = cv2.transform(anchors[None].astype(float), rotation)[0] + PAD
        values.append([t, coords.round(3).tolist()])
    job = {
        "canvas": SIZE, "fps": fps,
        "shots": [
            {"file": "scope.mp4", "until": 2.25, "keys": keys, "to": targets.tolist()},
            {"file": "dial.png", "until": 6.25, "keys": values, "to": anchors.tolist()}
        ],
        "strokes": strokes,
        "resolve": {"file": "mark.png", "time": [4.8, 5.72], "shine": .9}
    }
    (root / "film.json").write_text(json.dumps(job, indent=2) + "\n", encoding="utf-8")
