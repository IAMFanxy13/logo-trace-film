"""Registration in source pixels and cumulative drawing in screen pixels."""
import cv2
import numpy as np
from svg.path import Move, parse_path


def fit(source, target):
    """Least-squares translation, rotation and uniform scale, without reflection."""
    s, d = (np.asarray(p, dtype=float) for p in (source, target))
    if s.shape != d.shape or s.ndim != 2 or s.shape[1] != 2 or len(s) < 2:
        raise ValueError("Use at least two corresponding [x,y] landmarks per shot")
    z, w = (p[:, 0] + 1j * p[:, 1] for p in (s, d))
    u = z - z.mean()
    denom = np.vdot(u, u).real
    if denom < 1e-8:
        raise ValueError("Separate the source landmarks")
    a = np.vdot(u, w - w.mean()) / denom
    b = w.mean() - a * z.mean()
    if not np.isfinite([a, b]).all() or abs(a) < 1e-8:
        raise ValueError("Unusable landmarks. Check point order and spacing")
    matrix = np.array([[a.real, -a.imag, b.real], [a.imag, a.real, b.imag]])
    return matrix, float(np.abs(a * z + b - w).max())


def margin(matrix, source_size, output_size):
    """Smallest source margin of all four inverse-mapped output corners."""
    w, h = np.subtract(output_size, 1)
    corners = np.array([[0, 0], [w, 0], [0, h], [w, h]], dtype=float)
    mapped = cv2.transform(corners[None], cv2.invertAffineTransform(matrix))[0]
    return float(min(mapped.min(), (np.subtract(source_size, 1) - mapped).min()))


def follow(previous, current, points):
    """Forward/backward Lucas-Kanade check for short shots with textured anchors."""
    pts = np.asarray(points, np.float32).reshape(-1, 1, 2)
    nxt, ok, _ = cv2.calcOpticalFlowPyrLK(previous, current, pts, None)
    back, valid, _ = cv2.calcOpticalFlowPyrLK(current, previous, nxt, None)
    if not (ok & valid).all() or np.linalg.norm(pts - back, axis=2).max() > 1.5:
        raise ValueError("Track lost. Split the shot or supply manual keyframes")
    return nxt[:, 0, :]


def sample_path(data, scale):
    """Keep pen lifts separate, even when two subpaths are drawn in one cue."""
    lines = []
    for seg in parse_path(data):
        if isinstance(seg, Move):
            continue
        length = seg.length()
        if length < 1e-8:
            continue
        n = max(1, int(np.ceil(length * scale / 1.5)))
        points = np.array([seg.point(i / n) for i in range(n + 1)])
        lines.append(np.column_stack((points.real, points.imag)) * scale)
    if not lines:
        raise ValueError("Empty stroke. Supply SVG path data with visible length")
    return lines


class Stroke:
    def __init__(self, spec, scale):
        self.start, self.end = spec["time"]
        self.mode = spec.get("mode", "draw")
        if self.end <= self.start or self.mode not in ("draw", "fade"):
            raise ValueError("A stroke needs increasing times and draw or fade mode")
        self.width = max(1, round(spec.get("width", 3) * scale))
        self.gap = max(0, round(spec.get("gap", 0) * scale))
        self.crossings = [np.rint(np.array(c) * scale).astype(int) for c in spec.get("crossings", [])]
        self.parts = []
        self.length = 0
        factor, dx, dy = spec.get("place", [1, 0, 0])
        if factor <= 0:
            raise ValueError("Use a positive placement scale")
        for line in sample_path(spec["d"], scale * factor):
            line += np.array([dx, dy]) * scale
            distances = np.linalg.norm(np.diff(line, axis=0), axis=1)
            stops = np.r_[0, np.cumsum(distances)] + self.length
            self.parts.append((line, stops))
            self.length = stops[-1]

    def visible(self, progress):
        limit = self.length * progress
        result = []
        for line, stops in self.parts:
            if limit <= stops[0]:
                break
            if limit < stops[-1]:
                j = np.searchsorted(stops, limit)
                fraction = (limit - stops[j - 1]) / (stops[j] - stops[j - 1])
                tip = line[j - 1] + fraction * (line[j] - line[j - 1])
                line = np.vstack((line[:j], tip))
            result.append(np.rint(line * 64).astype(np.int32))
        return result

    def paint(self, ink, t):
        if t <= self.start:
            return
        p = min(1.0, (t - self.start) / (self.end - self.start))
        p = p * (.65 + .35 * p * (3 - 2 * p))
        fade = self.mode == "fade" and p < 1
        polylines = self.visible(1 if fade else p)
        before = ink.copy() if fade else None
        # Only this prefix may interrupt a path underneath it.
        if self.gap:
            if self.crossings:
                erase = np.zeros_like(ink)
                for x, y, r in self.crossings:
                    cv2.circle(erase, (x, y), r, 255, -1)
                reached = np.zeros_like(ink)
                cv2.polylines(reached, polylines, False, 255, self.width + 2 * self.gap, cv2.LINE_AA, 6)
                cv2.subtract(ink, cv2.min(erase, reached), dst=ink)
            else:
                cv2.polylines(ink, polylines, False, 0, self.width + 2 * self.gap, cv2.LINE_AA, 6)
        cv2.polylines(ink, polylines, False, 255, self.width, cv2.LINE_AA, 6)
        if fade:
            cv2.addWeighted(ink, p, before, 1 - p, 0, dst=ink)


def mask(strokes, seconds, size):
    ink = np.zeros(size[::-1], dtype=np.uint8)
    for stroke in strokes:
        stroke.paint(ink, seconds)
    return ink
