"""Decode exact frame indices and make shot or boundary review sheets."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageOps
from check_project import validate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--mode", choices=("shots", "boundaries", "all"), default="shots")
    parser.add_argument("--region", type=float, nargs=4, default=(.66, 0, 1, .16),
                        metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    args = parser.parse_args()
    data = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
    errors = validate(data)
    if errors:
        parser.error("; ".join(errors))
    left, top, right, bottom = args.region
    if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
        parser.error("region must be normalized ordered coordinates")
    raw = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                   "-show_streams", "-of", "json", str(args.video)])
    stream = json.loads(raw)["streams"][0]
    fps = float(Fraction(stream["avg_frame_rate"]))
    if abs(fps - data["fps"]) > .0001:
        parser.error("video frame rate differs from manifest")
    if stream.get("r_frame_rate") != stream.get("avg_frame_rate"):
        parser.error("use a constant frame rate review master")
    if stream.get("nb_frames") and int(stream["nb_frames"]) != data["total_frames"]:
        parser.error("video frame count differs from manifest")
    groups = []
    if args.mode in ("shots", "all"):
        for i, shot in enumerate(data["shots"]):
            a, b = shot.get("start"), shot.get("end")
            if type(a) is not int or type(b) is not int or not 0 <= a < b <= data["total_frames"]:
                parser.error(f"invalid shot interval {i}")
            groups.append((f"shot-{i:04}", [a, (a+b-1)//2, b-1]))
    if args.mode in ("boundaries", "all"):
        edges = {s["start"] for s in data["shots"]} | {s["end"] for s in data["shots"]}
        for cue in data.get("captions", []):
            edges.update((cue["start"], cue["end"]))
        for edge in sorted(edges):
            if type(edge) is not int or not 0 <= edge <= data["total_frames"]:
                parser.error("invalid boundary")
            frames = [n for n in (edge-1, edge, edge+1) if 0 <= n < data["total_frames"]]
            groups.append((f"boundary-{edge:08}", frames))
    if not groups:
        parser.error("no review frames requested")
    frames = sorted({n for _, group in groups for n in group})
    args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="documentary-frames-") as tmp:
        folder = Path(tmp)
        # Decode once from frame zero. select uses decoded frame indices, avoiding seek rounding.
        expression = "+".join(f"eq(n,{n})" for n in frames)
        filters = folder / "select.txt"
        filters.write_text(f"select='{expression}',scale=960:960:force_original_aspect_ratio=decrease",
                           encoding="ascii")
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(args.video),
                        "-filter_script:v", str(filters), "-fps_mode", "passthrough",
                        "-frames:v", str(len(frames)), "-threads:v", "1",
                        str(folder / "%08d.png")], check=True)
        images = sorted(folder.glob("*.png"))
        if len(images) != len(frames):
            raise RuntimeError("decoded sample count differs from requested frames")
        lookup = dict(zip(frames, images))
        for name, group in groups:
            page = Image.new("RGB", (480*len(group), 420), "#15262b")
            draw = ImageDraw.Draw(page)
            for column, frame in enumerate(group):
                with Image.open(lookup[frame]) as image:
                    preview = ImageOps.contain(image, (480, 270))
                    page.paste(preview, (column*480+(480-preview.width)//2, (270-preview.height)//2))
                    w, h = image.size
                    crop = image.crop((round(w*left), round(h*top), round(w*right), round(h*bottom)))
                    crop = ImageOps.contain(crop, (480, 110))
                    page.paste(crop, (column*480, 278))
                draw.text((column*480+8, 398), f"frame {frame}", fill="white")
            page.save(args.output / f"{name}.jpg", quality=92)
    (args.output / "index.json").write_text(json.dumps(
        [{"sheet": name+".jpg", "frames": group} for name, group in groups], indent=2), encoding="utf8")
    print(f"Created {len(groups)} sheets from {len(frames)} exact frames")


if __name__ == "__main__":
    main()
