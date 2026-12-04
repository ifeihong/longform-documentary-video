"""Validate a documentary review manifest. Python 3.10+, standard library only."""
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path


def validate(data):
    errors = []
    if not isinstance(data, dict):
        return ["manifest must be an object"]
    for field, default in (("fps", 0), ("minimum_seconds", 0), ("minimum_intro_seconds", 0)):
        value = data.get(field, default)
        if type(value) not in (int, float) or not math.isfinite(value) or value < 0 or (field == "fps" and value == 0):
            errors.append(f"{field}: invalid finite number")
    total = data.get("total_frames")
    if type(total) is not int or total <= 0:
        errors.append("total_frames must be a positive integer")
    for field in ("shots", "captions", "people", "chapters"):
        items = data.get(field, [])
        if not isinstance(items, list):
            errors.append(f"{field} must be an array")
            continue
        for index, item in enumerate(items):
            if not isinstance(item, dict):
                errors.append(f"{field}[{index}] must be an object")
                continue
            if field in ("shots", "captions", "chapters"):
                a, b = item.get("start"), item.get("end")
                if type(a) is not int or type(b) is not int or type(total) is not int or not 0 <= a < b <= total:
                    errors.append(f"{field}[{index}]: invalid interval")
            if field in ("shots", "people"):
                key = item.get("id", str(index) if field == "shots" else None)
                if not isinstance(key, str) or not key:
                    errors.append(f"{field}[{index}]: id must be a nonempty string")
            if field == "shots":
                for key in ("introduces",):
                    values = item.get(key, [])
                    if not isinstance(values, list) or any(not isinstance(v, str) for v in values):
                        errors.append(f"shot {index}: {key} must be an array of strings")
                for key in ("asset", "scene", "era", "grade", "motion"):
                    if key in item and not isinstance(item[key], str):
                        errors.append(f"shot {index}: {key} must be a string")
            if field == "people" and "important" in item and type(item["important"]) is not bool:
                errors.append(f"person {index}: important must be boolean")
    return errors


def check(data, root, content_hash=False):
    invalid = validate(data)
    if invalid:
        return {"errors": invalid, "review": []}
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
            if content_hash and path.is_file():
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
    unknown = introduced - people_ids if "people" in data else set()
    if unknown:
        errors.append(f"unknown introduced people {sorted(unknown)}")
    for person in data.get("people", []):
        threshold = person.get("minimum_intro_seconds", data.get("minimum_intro_seconds", 0))
        if type(threshold) not in (int, float) or not math.isfinite(threshold) or threshold < 0:
            errors.append(f"{person['id']}: invalid minimum_intro_seconds")
            continue
        intervals = person.get("introductions", [])
        if not isinstance(intervals, list):
            errors.append(f"{person['id']}: introductions must be an array")
            continue
        if threshold and not intervals:
            review.append({"person": person["id"], "reason": "introduction duration not recorded"})
        for interval in intervals:
            if not isinstance(interval, dict):
                errors.append(f"{person['id']}: invalid introduction")
                continue
            a, b = interval.get("start"), interval.get("end")
            if type(a) is not int or type(b) is not int or not 0 <= a < b <= total:
                errors.append(f"{person['id']}: invalid introduction interval")
            elif not any(person["id"] in shot.get("introduces", []) and shot["start"] <= a < b <= shot["end"] for shot in shots):
                errors.append(f"{person['id']}: introduction outside associated shot")
            elif (b-a)/fps < threshold:
                errors.append(f"{person['id']}: introduction below minimum duration")
    chapter_end = 0
    for chapter in data.get("chapters", []):
        a, b = chapter.get("start"), chapter.get("end")
        if type(a) is not int or type(b) is not int or not 0 <= a < b <= total:
            errors.append("invalid chapter interval")
            continue
        if a != chapter_end:
            errors.append("chapter gap or overlap")
        chapter_end = b
    if data.get("chapters") and chapter_end != total:
        errors.append("chapters do not cover full duration")
    for previous, current in zip(shots, shots[1:]):
        if previous.get("scene") and previous.get("scene") == current.get("scene"):
            for field in ("era", "grade"):
                if previous.get(field) and current.get(field) and previous[field] != current[field]:
                    review.append({"shots": [previous.get("id"), current.get("id")],
                                   "reason": f"continuous scene changes {field}"})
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
            (["content hash"] if not content_hash else []) +
            ["historical accuracy", "visual composition", "motion and audio playback",
             "perceptual similarity", "map label collisions", "character occlusion"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--content-hash", action="store_true", help="read assets to detect identical content")
    args = parser.parse_args()
    try:
        data = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
        report = check(data, args.manifest.resolve().parent, args.content_hash)
    except (OSError, ValueError) as exc:
        report = {"errors": [str(exc)], "review": []}
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(text + "\n", encoding="utf8")
    print(text)
    raise SystemExit(bool(report["errors"]))


if __name__ == "__main__":
    main()
