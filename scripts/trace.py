"""Local renderer for logo-trace-film. See references/recipe.md."""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np

from footage import image, local, registered
from geometry import Stroke, mask


def encode(frames, path, size, fps, total, audio=None):
    """Stream BGR frames into a fresh file. Leave any earlier result intact on failure."""
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-f", "rawvideo",
           "-pix_fmt", "bgr24", "-s", "%dx%d" % size, "-r", str(fps), "-i", "pipe:0"]
    if audio:
        cmd += ["-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
                "-c:a", "aac", "-b:a", "192k", "-af", "apad"]
    cmd += ["-t", f"{total / fps:.8f}", "-map_metadata", "-1", "-c:v", "libx264",
            "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        output = Path(tmp) / "film.mp4"
        with subprocess.Popen(cmd + [str(output)], stdin=subprocess.PIPE) as proc:
            with proc.stdin:
                for frame in frames:
                    proc.stdin.write(frame.tobytes())
            if proc.wait():
                raise RuntimeError("FFmpeg could not encode this film")
        output.replace(path)


class Resolve:
    """Move a single highlight across a stationary, full-canvas RGBA lockup."""
    def __init__(self, root, spec, size):
        self.start, self.end = spec["time"]
        self.shine = spec.get("shine", 0)
        mark = image(local(root, spec["file"]), cv2.IMREAD_UNCHANGED)
        if mark.ndim != 3 or mark.shape[2] != 4 or mark.dtype != np.uint8:
            raise ValueError("Use an 8-bit RGBA PNG for the final mark")
        if mark.shape[1] * size[1] != mark.shape[0] * size[0] or self.start >= self.end:
            raise ValueError("Match the mark to the canvas ratio and give increasing times")
        self.mark = cv2.resize(mark, size, interpolation=cv2.INTER_AREA)
        self.flat = self.light(0)
        self.x = np.linspace(0, 1, size[0], dtype=np.float32)

    def light(self, amount):
        rgb = self.mark[:, :, :3].astype(np.float32)
        rgb += (255 - rgb) * amount
        return np.rint(rgb * (self.mark[:, :, 3:] / 255.0)).astype(np.uint8)

    def apply(self, frame, t):
        if t <= self.start:
            return frame
        if t >= self.end:
            return self.flat
        p = (t - self.start) / (self.end - self.start)
        u = min(1, p * 1.4)
        sweep = self.shine * np.exp(-((self.x - (1.3 * p - .15)) / .055) ** 2)
        mark = self.light(sweep[None, :, None]) if self.shine else self.flat
        return cv2.addWeighted(frame, 1 - u, mark, u, 0)


def composite(plate, ink):
    # White ink with subpixel coverage.
    return cv2.bitwise_not(cv2.multiply(cv2.bitwise_not(plate),
                                        cv2.cvtColor(255 - ink, cv2.COLOR_GRAY2BGR),
                                        scale=1 / 255))


def run(recipe, output=None, width=None):
    recipe = Path(recipe)
    root = recipe.parent
    job = json.loads(recipe.read_text(encoding="utf-8-sig"))
    w, h = job["canvas"]
    width = width or w
    scale = width / w
    size = (width, round(h * scale))
    fps = job["fps"]
    if min(size) <= 0 or any(dim % 2 for dim in size) or size[1] * w != h * width or fps <= 0:
        raise ValueError("Use even dimensions with the canvas aspect ratio and positive fps")
    shots = job["shots"]
    ends = [0] + [round(shot["until"] * fps) for shot in shots]
    if not shots or any(a >= b for a, b in zip(ends, ends[1:])):
        raise ValueError("Each shot needs at least one frame and an increasing until time")
    for shot in shots:
        if "fade_out" in shot:
            a, b = shot["fade_out"]
            if b <= a:
                raise ValueError("Use increasing fade_out times")
    total = ends[-1]
    strokes = [Stroke(s, scale) for s in job["strokes"]]
    ending = Resolve(root, job["resolve"], size) if "resolve" in job else None
    audio = local(root, job["music"]) if "music" in job else None
    stats = []
    if output:
        output = Path(output).resolve()
        inputs = [recipe.resolve()] + [local(root, s["file"]) for s in shots]
        if output.suffix.lower() != ".mp4" or output in inputs or output == audio:
            raise ValueError("Pick a separate output .mp4 file")

    def stream():
        for shot, start, stop in zip(shots, ends, ends[1:]):
            row = {}
            stats.append(row)
            plates = registered(root, shot, stop - start, fps, size, scale, row, not output)
            for i, frame in enumerate(plates, start):
                if output:
                    t = i / fps
                    if ending and t >= ending.end:
                        yield ending.flat
                        continue
                    gain = shot.get("gain", 1)
                    if "fade_out" in shot:
                        a, b = shot["fade_out"]
                        gain *= min(1, max(0, (b - t) / (b - a)))
                    if gain != 1:
                        frame = cv2.convertScaleAbs(frame, alpha=gain)
                    frame = composite(frame, mask(strokes, t, size))
                    yield ending.apply(frame, t) if ending else frame
    if output:
        encode(stream(), output, size, fps, total, audio)
    else:
        for _ in stream():
            pass
    return {"size": size, "fps": fps, "frames": total, "shots": stats}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    demo = commands.add_parser("demo", help="Create a self-contained example and render it")
    demo.add_argument("directory", type=Path)
    for command in ("check", "render"):
        parser = commands.add_parser(command)
        parser.add_argument("recipe", type=Path)
        parser.add_argument("--width", type=int, help="Output width with unchanged aspect")
        if command == "render":
            parser.add_argument("output", type=Path)
    args = cli.parse_args()
    if args.command == "demo":
        from demo import build
        build(args.directory, encode)
        result = run(args.directory / "film.json", args.directory / "film.mp4")
    else:
        result = run(args.recipe, getattr(args, "output", None), args.width)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
