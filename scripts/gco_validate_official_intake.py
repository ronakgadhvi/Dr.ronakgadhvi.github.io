"""Private QA for manually normalized official Gujarat data.

This is not a downloader, XLS parser, mapping approval or publishing tool.
Run against locally acquired files outside the web repository. The original
and normalized CSV must both be present and match their recorded SHA-256.
Only a metadata/count report is emitted; it can never authorize release.
"""
import argparse
import csv
import hashlib
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

SCHEMAS = {
    "states": ("state_code", "name"),
    "districts": ("state_code", "district_code", "name", "census2011_district_code"),
    "subdistricts": ("state_code", "district_code", "subdistrict_code", "name", "census2011_subdistrict_code"),
    "villages": ("state_code", "district_code", "subdistrict_code", "village_code", "name", "census2011_village_code"),
    "local_bodies": ("state_code", "local_body_code", "name", "body_type"),
    "village_gp": ("state_code", "village_code", "local_body_code"),
    "census_villages": ("state_code", "census2011_district_code", "census2011_subdistrict_code", "census2011_village_code", "name", "households", "population", "male", "female"),
}
KEYS = {
    "states": ("state_code",), "districts": ("district_code",),
    "subdistricts": ("subdistrict_code",), "villages": ("village_code",),
    "local_bodies": ("local_body_code",), "village_gp": ("village_code", "local_body_code"),
    "census_villages": ("census2011_village_code",),
}
LEGACY_WIDTH = {"census2011_district_code": 3, "census2011_subdistrict_code": 5, "census2011_village_code": 6}
COUNTS = {"households", "population", "male", "female"}
HOSTS = {"www.data.gov.in", "data.gov.in", "api.data.gov.in", "lgdirectory.gov.in", "www.lgdirectory.gov.in", "censusindia.gov.in", "www.censusindia.gov.in"}
REQUIRED = set(SCHEMAS)

def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as src:
        for block in iter(lambda: src.read(1024*1024), b""):
            h.update(block)
    return h.hexdigest()

def local_file(root, name):
    if not isinstance(name, str) or Path(name).is_absolute():
        raise ValueError("File must be a relative path")
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError("File is missing or outside the intake directory")
    return path

def validate_manifest(manifest_path):
    manifest_path = Path(manifest_path).resolve()
    root = manifest_path.parent
    entries = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(entries, list):
        raise ValueError("Manifest must be a list")
    records = {kind: {} for kind in SCHEMAS}
    files = []
    errors = []
    seen_files = set()
    def fail(kind, line, message):
        errors.append({"kind": kind, "line": line, "error": message})
    for index, entry in enumerate(entries, 1):
        if not isinstance(entry, dict) or entry.get("kind") not in SCHEMAS:
            fail("manifest", index, "Unknown or missing dataset kind")
            continue
        kind = entry["kind"]
        row_count = 0
        entry_errors = len(errors)
        try:
            # The recorded source is checked syntactically, not independently authenticated.
            url = urlsplit(entry["source_url"])
            if url.scheme != "https" or url.hostname not in HOSTS or url.username or url.password or url.query or url.fragment:
                raise ValueError("Expected official HTTPS source reference without credentials, query or fragment")
            date.fromisoformat(entry["retrieved"])
            if not isinstance(entry["source_version"], str) or not entry["source_version"].strip():
                raise ValueError("Missing source version or explicit unknown notation")
            if not isinstance(entry["normalization_notes"], str) or not entry["normalization_notes"].strip():
                raise ValueError("Record original-to-canonical mapping and omissions")
            if entry["rights_status"] not in {"pending", "documented-for-review"}:
                raise ValueError("Rights status must stay pending or documented-for-review")
            if entry["rights_status"] == "documented-for-review" and not entry.get("rights_evidence"):
                raise ValueError("Missing exact-file rights evidence")
            original = local_file(root, entry["original_file"])
            normalized = local_file(root, entry["normalized_csv"])
            if normalized.suffix.lower() != ".csv":
                raise ValueError("Canonical input must be a CSV")
            if normalized in seen_files:
                raise ValueError("Duplicate normalized input file")
            seen_files.add(normalized)
            for path, key in ((original, "original_sha256"), (normalized, "normalized_sha256")):
                if not isinstance(entry.get(key), str) or sha(path) != entry[key].lower():
                    raise ValueError("SHA-256 mismatch")
            with normalized.open(encoding="utf-8-sig", newline="") as stream:
                reader = csv.DictReader(stream)
                if tuple(reader.fieldnames or ()) != SCHEMAS[kind]:
                    raise ValueError("Canonical headers do not match expected schema")
                for line, raw in enumerate(reader, 2):
                    row_count += 1
                    if None in raw or any(v is None for v in raw.values()):
                        fail(kind, line, "Missing or excess CSV cells"); continue
                    row = {k: v.strip() for k, v in raw.items()}
                    invalid = False
                    def bad(message):
                        nonlocal invalid
                        invalid = True
                        fail(kind, line, message)
                    if row["state_code"] != "24":
                        bad("Expected Gujarat state code 24")
                    for key, value in row.items():
                        if key in LEGACY_WIDTH:
                            if not value or re.fullmatch(r"0+", value):
                                row[key] = None
                                if kind == "census_villages":
                                    bad("Missing historical Census identity code")
                            elif not re.fullmatch(r"[0-9]{"+str(LEGACY_WIDTH[key])+r"}", value):
                                bad("Invalid historical Census code width")
                        elif key in COUNTS:
                            if not re.fullmatch(r"[0-9]+", value):
                                bad("Missing or invalid population/household count")
                            else:
                                row[key] = int(value)
                        elif key.endswith("_code") and key != "state_code":
                            if not re.fullmatch(r"[1-9][0-9]*", value):
                                bad("Invalid LGD code")
                        elif not value:
                            bad("Required value is empty")
                    if kind == "census_villages" and not invalid:
                        if row["population"] != row["male"] + row["female"]:
                            bad("Population does not equal male plus female")
                    if invalid:
                        continue
                    key = tuple(row[k] for k in KEYS[kind])
                    if key in records[kind]:
                        fail(kind, line, "Duplicate identity code"); continue
                    records[kind][key] = row
            if row_count == 0:
                raise ValueError("Empty normalized file")
        except (KeyError, TypeError, ValueError, OSError, csv.Error, UnicodeError) as exc:
            # Only fixed validation messages; do not echo paths or raw values from external files.
            message = str(exc) if type(exc) is ValueError and str(exc) in {
                "File must be a relative path", "File is missing or outside the intake directory",
                "Expected official HTTPS source reference without credentials, query or fragment",
                "Missing source version or explicit unknown notation",
                "Record original-to-canonical mapping and omissions", "Rights status must stay pending or documented-for-review",
                "Missing exact-file rights evidence", "Canonical input must be a CSV", "Duplicate normalized input file",
                "SHA-256 mismatch", "Canonical headers do not match expected schema", "Empty normalized file"
            } else "Invalid manifest entry, date or unreadable input"
            fail(kind, index, message)
        files.append({"kind":kind, "rows_read":row_count, "file_checks_passed":len(errors)==entry_errors})
    def parent(kind, row, target, key):
        match = records[target].get((row[key],))
        if match is None:
            fail(kind, None, "Missing "+target+" parent")
        return match
    for name in ("districts", "subdistricts", "villages", "local_bodies", "village_gp"):
        for row in records[name].values():
            parent(name, row, "states", "state_code")
    for row in records["subdistricts"].values():
        parent("subdistricts", row, "districts", "district_code")
    for row in records["villages"].values():
        parent("villages", row, "districts", "district_code")
        taluka = parent("villages", row, "subdistricts", "subdistrict_code")
        if taluka and taluka["district_code"] != row["district_code"]:
            fail("villages", None, "Village and taluka district disagree")
    for row in records["village_gp"].values():
        parent("village_gp", row, "villages", "village_code")
        body = parent("village_gp", row, "local_bodies", "local_body_code")
        if body and body["body_type"].casefold() != "gram panchayat":
            fail("village_gp", None, "Mapped body is not explicitly classified as Gram Panchayat")
    # Report candidate exact historical-code joins only; they are not approved links.
    # Duplicate 2011 codes among different current villages are ambiguous, not silently merged.
    legacy = {}
    for row in records["villages"].values():
        code = row["census2011_village_code"]
        if code:
            legacy[code] = legacy.get(code, 0) + 1
    census = records["census_villages"]
    candidates = 0
    for row in records["villages"].values():
        code = row["census2011_village_code"]
        h = census.get((code,)) if code and legacy[code] == 1 else None
        if not h:
            continue
        d = records["districts"].get((row["district_code"],))
        t = records["subdistricts"].get((row["subdistrict_code"],))
        # Do not move historical population across current geography; the two
        # historical parent codes must agree before a candidate link is counted.
        if d and t and d["census2011_district_code"] == h["census2011_district_code"] and t["census2011_subdistrict_code"] == h["census2011_subdistrict_code"]:
            candidates += 1
    missing = sorted(k for k in REQUIRED if not records[k])
    return {
        "releaseReady": False, "publicationAllowed": False, "geometryValidated": False,
        "sourceCompletenessConfirmed": False, "rightsCleared": False,
        "files": files, "record_counts": {k: len(v) for k, v in records.items()},
        "missing_kinds": missing, "error_count": len(errors), "errors": errors[:200],
        "ambiguous_legacy_village_codes": sum(n > 1 for n in legacy.values()),
        "candidate_exact_historical_joins": candidates,
        "status": "failed-structural-checks" if errors else "partial-intake" if missing else "structural-checks-passed-not-cleared"
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    args = parser.parse_args()
    try:
        report = validate_manifest(args.manifest)
    except (OSError, ValueError, TypeError, UnicodeError):
        parser.exit(2, "Invalid or unreadable manifest. No source rows emitted.\n")
    print(json.dumps(report, indent=2))
    return 2 if report["error_count"] else 1 if report["missing_kinds"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
