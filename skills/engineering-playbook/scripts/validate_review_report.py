"""Validate a review against frozen UTF-8 snapshots and calculate its readiness."""

import argparse
from fractions import Fraction
import hashlib
from itertools import groupby
import json
from pathlib import Path
import re


DEFAULT_PROFILE = Path(__file__).resolve().parents[1] / "references/prd-readiness-v1.json"
MATERIAL_STATES = {"reviewed", "partial", "unreadable", "missing"}
ASSESSMENT_STATES = {"met", "partial", "unmet", "unknown", "not_applicable"}
FINDING_STATES = {"confirmed", "pending", "resolved"}
SEVERITIES = {"blocker", "high", "medium", "low"}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON member {key!r}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"invalid JSON constant {value}")


def parse_json(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_object,
                      parse_constant=reject_constant)


def require_object(value, name):
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be an object")
    return value


def require_array(value, name):
    if not isinstance(value, list):
        raise ValueError(f"{name} must be an array")
    return value


def require_text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a nonempty string")
    return value


def require_bool(value, name):
    if not isinstance(value, bool):
        raise ValueError(f"{name} must be a boolean")
    return value


def require_int(value, name, minimum, maximum=None):
    if type(value) is not int or value < minimum or (maximum is not None and value > maximum):
        bounds = f"between {minimum} and {maximum}" if maximum is not None else f"at least {minimum}"
        raise ValueError(f"{name} must be an integer {bounds}")
    return value


def require_choice(value, name, choices):
    if require_text(value, name) not in choices:
        raise ValueError(f"{name} must be one of {', '.join(sorted(choices))}")
    return value


def records_by_id(value, name):
    records = {}
    for index, item in enumerate(require_array(value, name), start=1):
        item = require_object(item, f"{name}[{index}]")
        identifier = require_text(item.get("id"), f"{name}[{index}].id")
        if identifier in records:
            raise ValueError(f"duplicate {name} id {identifier!r}")
        records[identifier] = item
    return records


def schema_version(document, name):
    require_object(document, name)
    require_int(document.get("schema_version"), f"{name}.schema_version", 1, 1)


def read_profile(path, expected_id):
    data = path.read_bytes()
    profile = parse_json(data)
    schema_version(profile, "profile")
    if require_text(profile.get("id"), "profile.id") != expected_id:
        raise ValueError("report profile_id does not match the selected profile")
    threshold = require_int(profile.get("threshold"), "profile.threshold", 0, 100)
    criteria = records_by_id(profile.get("criteria"), "criteria")
    if not criteria:
        raise ValueError("profile must define at least one criterion")
    for identifier, criterion in criteria.items():
        name = f"criterion {identifier!r}"
        require_int(criterion.get("weight"), f"{name}.weight", 1)
        require_bool(criterion.get("critical"), f"{name}.critical")
        for field in ("label", "dimension", "guidance"):
            require_text(criterion.get(field), f"{name}.{field}")
    return threshold, criteria, {
        "id": expected_id, "sha256": hashlib.sha256(data).hexdigest(), "threshold": threshold,
    }


def read_frozen_bytes(item, snapshot_root, name, path_field, digest_field):
    location = f"{name}.{path_field}"
    relative = Path(require_text(item.get(path_field), location))
    if relative.is_absolute():
        raise ValueError(f"{location} must be relative to the snapshot root")
    path = (snapshot_root / relative).resolve(strict=False)
    if not path.is_relative_to(snapshot_root):
        raise ValueError(f"{location} is outside the snapshot root")
    if not path.is_file():
        raise ValueError(f"{location} is not a regular file")
    checksum = require_text(item.get(digest_field), f"{name}.{digest_field}")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != checksum:
        raise ValueError(f"{name}.{digest_field} does not match the frozen file")
    return data


def read_location_map(item, snapshot_root, name, line_count):
    data = read_frozen_bytes(item, snapshot_root, name, "locator_map", "locator_sha256")
    location_map = parse_json(data)
    schema_version(location_map, "locator map")
    if location_map.get("snapshot_sha256") != item["sha256"]:
        raise ValueError(f"{name} location map snapshot_sha256 does not match the snapshot")
    source_digest = require_text(item.get("source_sha256"), f"{name}.source_sha256")
    if re.fullmatch(r"[0-9a-f]{64}", source_digest) is None or location_map.get("source_sha256") != source_digest:
        raise ValueError(f"{name} location map source_sha256 does not match")
    if location_map.get("source_version") != item["version"]:
        raise ValueError(f"{name} location map source version does not match")
    if location_map.get("source_label") != item["source"]:
        raise ValueError(f"{name} location map source label does not match")
    capture = require_choice(location_map.get("capture_status"), "locator map capture_status", {"complete", "partial"})
    if "capture_status" in item and item["capture_status"] != capture:
        raise ValueError(f"{name} location map capture_status does not match")
    if capture == "partial" and item["state"] == "reviewed":
        raise ValueError(f"{name} has a partial capture and cannot be marked reviewed")
    locators = require_array(location_map.get("locators"), "locator map locators")
    if len(locators) != line_count:
        raise ValueError(f"{name} location map line count does not match the snapshot")
    for locator in locators:
        if locator is not None:
            require_text(locator, "source locator")
            if len(locator.splitlines()) != 1 or locator != locator.strip():
                raise ValueError(f"{name} source locator must be a single trimmed line")
    return locators


def read_snapshot(item, snapshot_root, name):
    data = read_frozen_bytes(item, snapshot_root, name, "snapshot", "sha256")
    lines = data.decode("utf-8").splitlines(keepends=True)
    has_map = any(field in item for field in ("locator_map", "locator_sha256", "capture_status"))
    locators = read_location_map(item, snapshot_root, name, len(lines)) if has_map else None
    return lines, locators


def validate_materials(report, snapshot_root):
    scope_complete = require_bool(report.get("material_scope_complete"), "material_scope_complete")
    materials = records_by_id(report.get("materials"), "materials")
    snapshots = {}
    required_count = 0
    missing_required = []
    for identifier, item in materials.items():
        name = f"material {identifier!r}"
        require_text(item.get("source"), f"{name}.source")
        require_text(item.get("version"), f"{name}.version")
        required = require_bool(item.get("required"), f"{name}.required")
        state = require_choice(item.get("state"), f"{name}.state", MATERIAL_STATES)
        if state in {"reviewed", "partial"}:
            snapshots[identifier] = read_snapshot(item, snapshot_root, name)
        elif any(field in item for field in ("snapshot", "sha256", "locator_map", "locator_sha256")):
            raise ValueError(f"{name} with state {state!r} cannot have snapshot files")
        if required:
            required_count += 1
            if state != "reviewed":
                missing_required.append(identifier)
    return snapshots, {
        "reviewed": required_count - len(missing_required),
        "known": required_count,
        "scope_complete": scope_complete,
        "missing_required": missing_required,
    }


def validate_evidence(value, snapshots, name, *, required):
    items = require_array(value, f"{name}.evidence")
    if required and not items:
        raise ValueError(f"{name} must include evidence")
    for index, evidence in enumerate(items, start=1):
        location = f"{name}.evidence[{index}]"
        evidence = require_object(evidence, location)
        material_id = require_text(evidence.get("material_id"), f"{location}.material_id")
        if material_id not in snapshots:
            raise ValueError(f"{location} has no readable snapshot for material {material_id!r}")
        lines, locators = snapshots[material_id]
        quote = require_text(evidence.get("quote"), f"{location}.quote")
        if locators is not None and "start_line" not in evidence and "end_line" not in evidence:
            locator = require_text(evidence.get("locator"), f"{location}.locator")
            slices = groupby(zip(locators, lines, strict=True), key=lambda row: row[0])
            if not any(anchor == locator and quote in "".join(line for _, line in rows) for anchor, rows in slices):
                raise ValueError(f"{location}.quote is absent from the frozen source locator")
            continue
        start = require_int(evidence.get("start_line"), f"{location}.start_line", 1, len(lines))
        end = require_int(evidence.get("end_line"), f"{location}.end_line", start, len(lines))
        if quote not in "".join(lines[start - 1:end]):
            raise ValueError(f"{location}.quote is absent from the frozen line range")
        if locators is not None:
            locator = require_text(evidence.get("locator"), f"{location}.locator")
            if any(mapped != locator for mapped in locators[start - 1:end]):
                raise ValueError(f"{location}.locator does not match the frozen line range")
        elif "locator" in evidence:
            raise ValueError(f"{location}.locator requires a frozen location map")


def validate_findings(value, snapshots):
    findings = records_by_id(value, "findings")
    numbers = set()
    blocked = False
    pending_blocker = False
    for identifier, item in findings.items():
        name = f"finding {identifier!r}"
        require_text(item.get("title"), f"{name}.title")
        number = require_int(item.get("number"), f"{name}.number", 1)
        if number in numbers:
            raise ValueError(f"duplicate finding number {number}")
        numbers.add(number)
        status = require_choice(item.get("status"), f"{name}.status", FINDING_STATES)
        severity = require_choice(item.get("severity"), f"{name}.severity", SEVERITIES)
        validate_evidence(item.get("evidence"), snapshots, name, required=status == "confirmed")
        for field in ("trigger", "impact", "question"):
            if field in item:
                require_text(item[field], f"{name}.{field}")
        if severity == "blocker":
            blocked = blocked or status == "confirmed"
            pending_blocker = pending_blocker or status == "pending"
    return blocked, pending_blocker


def one_digit(value):
    tenths, remainder = divmod(value.numerator * 10, value.denominator)
    return (tenths + (remainder * 2 >= value.denominator)) / 10


def assess(report, profile_path, snapshots):
    assessments = records_by_id(report.get("assessments"), "assessments")
    if "profile_id" not in report:
        raise ValueError("report.profile_id must select a profile or be null")
    profile_id = report["profile_id"]
    score = {"score": None, "score_range": None, "scoring_coverage": None, "scoring_profile": None,
             "assessment_scores": {}}
    if profile_id is None:
        if assessments:
            raise ValueError("an unscored report cannot include assessments")
        return "not_applicable", score
    require_text(profile_id, "report.profile_id")
    threshold, criteria, profile_receipt = read_profile(profile_path, profile_id)
    score["scoring_profile"] = profile_receipt
    missing = sorted(criteria.keys() - assessments.keys())
    if missing:
        raise ValueError(f"missing assessment for {', '.join(missing)}")
    unexpected = sorted(assessments.keys() - criteria.keys())
    if unexpected:
        raise ValueError(f"unknown assessment criterion {', '.join(unexpected)}")

    total = judged = 0
    earned = Fraction(0)
    critical_unknown = False
    for identifier, item in assessments.items():
        name = f"assessment {identifier!r}"
        require_text(item.get("reason"), f"{name}.reason")
        status = require_choice(item.get("status"), f"{name}.status", ASSESSMENT_STATES)
        validate_evidence(item.get("evidence"), snapshots, name, required=status != "unknown")
        criterion = criteria[identifier]
        weight = criterion["weight"]
        points = {"max_points": weight, "earned_points": None, "deducted_points": None}
        score["assessment_scores"][identifier] = points
        if status == "not_applicable":
            points["max_points"] = 0
            continue
        total += weight
        if status == "unknown":
            critical_unknown = critical_unknown or criterion["critical"]
            continue
        judged += weight
        awarded = weight * {"met": 1, "partial": Fraction(1, 2), "unmet": 0}[status]
        earned += awarded
        points.update(earned_points=float(awarded), deducted_points=float(weight - awarded))

    if not total:
        return "not_applicable", score
    score["scoring_coverage"] = one_digit(Fraction(100 * judged, total))
    if not judged:
        return "needs_evidence", score
    lower = 100 * earned / total
    upper = 100 * (earned + total - judged) / total
    if judged == total:
        score["score"] = one_digit(lower)
    else:
        score["score_range"] = [one_digit(lower), one_digit(upper)]

    if critical_unknown or lower < threshold <= upper:
        return "needs_evidence", score
    if upper < threshold:
        return "below_threshold", score
    return "ready", score


def check_current_sources(materials, source_checks):
    by_id = {item["id"]: item for item in materials}
    checked = {}
    for identifier, filename in source_checks:
        if identifier not in by_id or identifier in checked:
            raise ValueError(f"expected a unique known material ID for --check-source: {identifier!r}")
        material = by_id[identifier]
        expected = material.get("source_sha256", material.get("sha256"))
        path = Path(filename)
        if material["state"] not in {"reviewed", "partial"} or not expected or not path.is_file():
            raise ValueError(f"material {identifier!r} has no comparable current source")
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != expected:
            raise ValueError(f"material {identifier!r} source changed after capture")
        checked[identifier] = expected
    return checked


def validate_report(report, snapshot_root, profile_path=DEFAULT_PROFILE, *, source_checks=()):
    schema_version(report, "report")
    report_id = require_text(report.get("report_id"), "report.report_id")
    require_text(report.get("scope"), "report.scope")
    require_text(report.get("candidate"), "report.candidate")
    if "previous_report_id" in report:
        previous_id = require_text(report["previous_report_id"], "report.previous_report_id")
        if previous_id == report_id:
            raise ValueError("previous_report_id must identify a different report")
    snapshot_root = snapshot_root.resolve(strict=True)
    if not snapshot_root.is_dir():
        raise ValueError("snapshot root must be a directory")
    snapshots, coverage = validate_materials(report, snapshot_root)
    blocked, pending_blocker = validate_findings(report.get("findings"), snapshots)
    verdict, score = assess(report, profile_path, snapshots)
    if blocked:
        verdict = "blocked"
    elif pending_blocker or not coverage["scope_complete"] or coverage["missing_required"]:
        verdict = "needs_evidence"
    result = {"report_id": report_id, "verdict": verdict, **score, "material_coverage": coverage}
    if source_checks:
        result["checked_sources"] = check_current_sources(report["materials"], source_checks)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--snapshot-root", type=Path, required=True)
    parser.add_argument("--profile", type=Path, default=DEFAULT_PROFILE)
    parser.add_argument("--check-source", action="append", nargs=2, default=[],
                        metavar=("MATERIAL_ID", "LOCAL_PATH"),
                        help="recheck explicitly authorized local source bytes before returning the verdict")
    args = parser.parse_args()
    try:
        result = validate_report(parse_json(args.report.read_bytes()), args.snapshot_root, args.profile,
                                 source_checks=args.check_source)
    except (OSError, RuntimeError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
