"""Make first/middle/last frame sheets and top-right crops for each shot."""
import argparse
import io
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
    args.output.mkdir(parents=True, exist_ok=True)
    for index, shot in enumerate(data["shots"]):
        a, b = shot["start"], shot["end"]
        page = Image.new("RGB", (1440, 400), "#15262b")
        for column, frame in enumerate((a, (a + b - 1) // 2, b - 1)):
            raw = subprocess.check_output([
                "ffmpeg", "-v", "error", "-ss", f"{frame / data['fps']:.9f}",
                "-i", str(args.video), "-frames:v", "1", "-f", "image2pipe",
                "-c:v", "png", "-threads:v", "1", "-"])
            with Image.open(io.BytesIO(raw)) as image:
                page.paste(image.resize((480, 270)), (column * 480, 0))
                w, h = image.size
                corner = image.crop((round(w * .66), 0, w, round(h * .16)))
                corner.thumbnail((480, 100))
                page.paste(corner, (column * 480, 278))
        ImageDraw.Draw(page).text((8, 382), f"shot {index} frames [{a}, {b})", fill="white")
        page.save(args.output / f"{index:04}.jpg", quality=92)
    print(f"Created {len(data['shots'])} review sheets")


if __name__ == "__main__":
    main()
