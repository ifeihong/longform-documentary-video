"""Regression checks for malformed manifests, coverage and frame extraction."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_project import check


class ProjectChecks(unittest.TestCase):
    def setUp(self):
        self.data = {"fps": 24, "total_frames": 24,
                     "shots": [{"id": "a", "start": 0, "end": 24, "introduces": ["p"]}]}

    def test_invalid_input_reports_errors(self):
        for field, value in (("fps", float("nan")), ("fps", float("inf")),
                             ("minimum_seconds", -1), ("shots", ["bad"])):
            data = copy.deepcopy(self.data)
            data[field] = value
            self.assertTrue(check(data, Path("."))["errors"])
        self.data["shots"][0]["introduces"] = "person"
        self.assertTrue(check(self.data, Path("."))["errors"])

    def test_missing_people_is_uncovered(self):
        report = check(self.data, Path("."))
        self.assertFalse(report["errors"])
        self.assertIn("people", report["not_checked"])

    def test_introduction_minimum(self):
        self.data["people"] = [{"id": "p", "minimum_intro_seconds": 2,
                               "introductions": [{"start": 0, "end": 24}]}]
        self.assertTrue(any("minimum duration" in s for s in check(self.data, Path("."))["errors"]))

    def test_renamed_content_optional(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("one", "two"):
                (root/name).write_bytes(b"same content")
            self.data["shots"] = [
                {"id": "a", "start": 0, "end": 12, "asset": "one"},
                {"id": "b", "start": 12, "end": 24, "asset": "two"}]
            self.assertFalse(check(self.data, root)["review"])
            self.assertEqual(len(check(self.data, root, True)["review"]), 1)

    def test_frame_sampling_and_portrait_layout(self):
        from PIL import Image
        script = Path(__file__).resolve().parents[1]/"scripts/contact_sheet.py"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Each frame has a distinct uniform luminance, enabling sample identity checks.
            for i in range(24):
                Image.new("RGB", (90, 160), (i*9,)*3).save(root/f"{i:03}.png")
            subprocess.run(["ffmpeg", "-v", "error", "-framerate", "24", "-i", str(root/"%03d.png"),
                            "-c:v", "libx264", "-crf", "0", "-pix_fmt", "yuv444p", str(root/"test.mp4")], check=True)
            self.data["captions"] = [{"start": 5, "end": 16}]
            (root/"project.json").write_text(json.dumps(self.data))
            subprocess.run([sys.executable, "-B", str(script), str(root/"project.json"),
                            str(root/"test.mp4"), str(root/"review"), "--mode", "all",
                            "--region", "0", "0", "1", "1"], check=True)
            index = json.loads((root/"review/index.json").read_text())
            self.assertIn({"sheet": "boundary-00000005.jpg", "frames": [4, 5, 6]}, index)
            with Image.open(root/"review/boundary-00000005.jpg") as image:
                for column, frame in enumerate((4, 5, 6)):
                    self.assertLess(abs(image.getpixel((column*480+240, 130))[0]-frame*9), 5)
                self.assertTrue(all(abs(a-b) < 3 for a,b in zip(image.getpixel((10, 130)), (21, 38, 43))))


if __name__ == "__main__":
    unittest.main()
