"""Validate a documentary review manifest. Python 3.10+, standard library only."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path


def check(data, root):
    errors, review = [], []
    fps = data.get("fps", 0)
    total = data.get("total_frames", 0)
    if not isinstance(fps, (float, int)) or isinstance(fps, bool) or fps <= 0:
        return {"errors": ["fps must be positive"], "review": review}
    if type(total) is not int or total <= 0:
        return {"errors": ["total_frames must be a positive integer"], "review": review}
    shots = data.get("shots", [])
    if not shots:
        errors.append("shots must contain at least one shot")
    cursor = 0
    seen = set()
    assets = defaultdict(list)
    introduced = set()
    content = defaultdict(list)
    fingerprints = {}
    for i, shot in enumerate(shots):
        key = shot.get("id", str(i))
        if key in seen:
            errors.append(f"duplicate shot id {key}")
        seen.add(key)
        a, b = shot.get("start"), shot.get("end")
        if type(a) is not int or type(b) is not int or not 0 <= a < b <= total:
            errors.append(f"{key}: invalid frame interval")
            continue
        if a != cursor:
            errors.append(f"{key}: expected start {cursor}, got {a}")
        cursor = b
        introduced.update(shot.get("introduces", []))
        asset = shot.get("asset")
        if asset:
            path = (root / asset).resolve()
            if not path.is_file():
                errors.append(f"{key}: missing asset {asset}")
            use = (key, shot.get("scene"), shot.get("era"))
            assets[str(path)].append(use)
            if path.is_file():
                if path not in fingerprints:
                    digest = hashlib.sha256()
                    with path.open("rb") as stream:
                        for block in iter(lambda: stream.read(1024 * 1024), b""):
                            digest.update(block)
                    fingerprints[path] = digest.hexdigest()
                content[fingerprints[path]].append((str(path), use))
    if cursor != total:
        errors.append(f"shots end at {cursor}, expected {total}")
    if total / fps < data.get("minimum_seconds", 0):
        errors.append("duration below minimum_seconds")
    cursor = 0
    for i, cue in enumerate(data.get("captions", [])):
        a, b = cue.get("start"), cue.get("end")
        if type(a) is not int or type(b) is not int or not 0 <= a < b <= total:
            errors.append(f"caption {i}: invalid interval")
            continue
        if a < cursor:
            errors.append(f"caption {i}: overlapping or unsorted")
        cursor = b
    people_ids = set()
    for person in data.get("people", []):
        key = person.get("id")
        if not key or key in people_ids:
            errors.append(f"missing or duplicate person id {key}")
        people_ids.add(key)
        if person.get("important"):
            for field in ("display_name", "attested_name", "name_type", "role", "life", "tenure", "source"):
                if not person.get(field):
                    errors.append(f"{key}: missing {field}")
            if key not in introduced:
                errors.append(f"{key}: no introduction shot")
    unknown = introduced - people_ids
    if unknown:
        errors.append(f"unknown introduced people {sorted(unknown)}")
    for asset, uses in assets.items():
        if len(uses) > 1:
            review.append({"asset": asset, "uses": uses, "reason": "review repeated source and era continuity"})
    for digest, uses in content.items():
        if len({path for path, _ in uses}) > 1:
            review.append({"sha256": digest, "uses": uses,
                           "reason": "identical content under different paths"})
    return {"errors": errors, "review": review,
            "coverage": {"shots": len(shots), "captions": len(data.get("captions", [])),
                         "people": len(people_ids)},
            "not_checked": [k for k in ("captions", "people") if k not in data] +
            ["historical accuracy", "visual composition", "motion and audio playback",
             "perceptual similarity", "map label collisions", "character occlusion"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
    report = check(data, args.manifest.resolve().parent)
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(text + "\n", encoding="utf8")
    print(text)
    raise SystemExit(bool(report["errors"]))


if __name__ == "__main__":
    main()
