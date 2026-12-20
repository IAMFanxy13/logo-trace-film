"""Run with python -m unittest discover -s scripts -v."""
import json
import tempfile
import unittest
from pathlib import Path

import cv2
import numpy as np

from demo import build, line
from geometry import Stroke, fit, follow, margin, mask
from trace import encode, run


class RegistrationTest(unittest.TestCase):
    def test_rotation_without_reflection(self):
        source = np.array([[0, 0], [40, 0], [0, 40]])
        target = np.array([[84, 4], [84, 84], [4, 4]])
        matrix, error = fit(source, target)
        self.assertLess(error, 1e-6)
        self.assertGreater(np.linalg.det(matrix[:, :2]), 0)
        self.assertLess(margin(matrix, (41, 41), (90, 90)), 0)
        target[2, 1] += 20
        self.assertGreater(fit(source, target)[1], 3)

    def test_motion_tracking(self):
        before = np.zeros((170, 260), np.uint8)
        landmarks = np.float32([[46, 50], [191, 60], [133, 119]])
        for x, y in landmarks.astype(int):
            cv2.drawMarker(before, (x, y), 230, cv2.MARKER_CROSS, 15, 3)
        after = cv2.warpAffine(before, np.float32([[1, 0, 6], [0, 1, -3]]), (260, 170))
        tracked = follow(before, after, landmarks)
        np.testing.assert_allclose(tracked, landmarks + [6, -3], atol=.2)


class DrawingTest(unittest.TestCase):
    def test_cover_travels_with_the_pen(self):
        lower = Stroke(line("M40 12 V90 M160 12 V90", 0, 1), 1)
        upper = Stroke(line("M10 50 H190", 1, 2, gap=7), 1)
        partial = mask([lower, upper], 1.5, (200, 100))
        self.assertEqual(partial[56, 40], 0)
        self.assertEqual(partial[56, 160], 255)
        self.assertEqual(partial[50, 40], 255)
        self.assertEqual(mask([lower, upper], 2, (200, 100))[56, 160], 0)

    def test_no_pen_lift_bridge_and_localized_cut(self):
        bottom = Stroke(line("M40 10 V90 M160 10 V90", 0, 1), 1)
        top = Stroke(dict(line("M0 0 H90", 1, 2, 7), place=[2, 10, 50],
                          crossings=[[40, 50, 18]]), 1)
        self.assertEqual(mask([bottom], 1, (200, 100))[50, 100], 0)
        final = mask([bottom, top], 2, (200, 100))
        self.assertEqual(final[56, 40], 0)
        self.assertEqual(final[56, 160], 255)

    def test_fade_covers_gradually(self):
        a = Stroke(line("M40 0 V90", 0, 1), 1)
        b = Stroke(dict(line("M0 40 H90", 1, 2, 8), mode="fade"), 1)
        ink = mask([a, b], 1.5, (100, 100))
        self.assertAlmostEqual(int(ink[46, 40]), 128, delta=1)
        self.assertAlmostEqual(int(ink[40, 80]), 128, delta=1)


class FilmTest(unittest.TestCase):
    def test_full_demo_and_uncovered_frame(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root, encode)
            recipe = root / "film.json"
            movie = root / "sample.mp4"
            report = run(recipe, movie, 480)
            self.assertEqual(report["frames"], 150)
            cap = cv2.VideoCapture(str(movie))
            try:
                frames = 0
                while True:
                    ok, frame = cap.read()
                    if not ok:
                        break
                    frames += 1
                    if frames == 111:
                        self.assertGreater(frame[63, 240].min(), 140)
                        self.assertGreater(frame[207, 240].min(), 140)
                    if frames == 150:
                        self.assertEqual(frame.shape, (270, 480, 3))
                        self.assertLess(frame[0, 0].max(), 10)
                        self.assertGreater(frame[135, 150, 0], 130)
                self.assertEqual(frames, 150)
            finally:
                cap.release()
            job = json.loads(recipe.read_text())
            job["shots"][0]["to"] = (np.array(job["shots"][0]["to"]) + [250, 0]).tolist()
            recipe.write_text(json.dumps(job))
            with self.assertRaisesRegex(ValueError, "Uncovered frame"):
                run(recipe)


if __name__ == "__main__":
    unittest.main()
