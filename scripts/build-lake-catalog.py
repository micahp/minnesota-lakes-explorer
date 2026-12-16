"""Candidate survey catalog: join immutable DNR IDs, never lake names."""
import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

def canonical_id(raw):
    value = str(raw).strip()
    if value.startswith('="') and value.endswith('"'):
        value = value[2:-1]
    if not re.fullmatch(r"[0-9]{6,8}", value) or int(value) == 0:
        return None
    return value.zfill(8)

def compact_text(raw, maximum):
    if raw is None:
        return None
    value = str(raw).strip()
    if not value or value.casefold().startswith("unknown") or value.casefold() in ("nan", "n/a") or len(value.encode()) > maximum or any(ord(c) < 32 or ord(c) == 127 for c in value):
        return None
    return value

def finite_float(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def build(metadata, catches):
    rejected = Counter()
    by_id = {}
    ambiguous = set()
    for row in metadata:
        key = canonical_id(row.get("DOW"))
        name = compact_text(row.get("LAKE_NAME"), 160)
        county = compact_text(row.get("COUNTY_NAME"), 120)
        if not key or not name or not county:
            rejected["metadata_missing_id_name_or_county"] += 1
            continue
        value = {"mapId": key, "name": name, "county": county,
                 "latitude": finite_float(row.get("LAKE_CENTER_LAT_DD5")),
                 "longitude": finite_float(row.get("LAKE_CENTER_LONG_DD5")),
                 "areaAcres": finite_float(row.get("LAKE_AREA_GIS_ACRES")),
                 "maxDepthFt": finite_float(row.get("MAX_DEPTH_FEET"))}
        if key in by_id and by_id[key] != value:
            ambiguous.add(key)
        else:
            by_id[key] = value
    for key in ambiguous:
        by_id.pop(key, None)
    rejected["conflicting_metadata_ids"] = len(ambiguous)

    histories = defaultdict(lambda: {"species": set(), "first": None, "last": None, "rows": 0})
    for row in catches:
        key = canonical_id(row.get("ID"))
        if not key:
            rejected["nonnumeric_or_invalid_survey_id"] += 1
            continue
        if key not in by_id:
            rejected["survey_id_not_in_unambiguous_metadata"] += 1
            continue
        species = compact_text(row.get("SPECIES_CODE"), 120)
        if not species or "," in species:
            rejected["invalid_species"] += 1
            continue
        count = finite_float(row.get("TOTAL_CATCH"))
        if count is None or count <= 0:
            rejected["no_positive_catch_evidence"] += 1
            continue
        try:
            day = date.fromisoformat(str(row["SURVEY_DATE"])).isoformat()
        except (ValueError, KeyError):
            rejected["invalid_survey_date"] += 1
            continue
        h = histories[key]
        h["species"].add(species.casefold())
        h["first"] = min(h["first"] or day, day)
        h["last"] = max(h["last"] or day, day)
        h["rows"] += 1

    records, catalog = [], []
    for key, h in sorted(histories.items()):
        meta = by_id[key]
        species = sorted(s[0].upper() + s[1:] for s in h["species"])
        if len(species) > 200 or len(", ".join(species).encode()) > 4096:
            rejected["lake_record_exceeds_contract_limits"] += 1
            continue
        record = {k: meta[k] for k in ("mapId", "name", "county")}
        record.update(species=species, firstSurveyDate=h["first"], lastSurveyDate=h["last"])
        records.append(record)
        catalog.append({**meta, **record, "positiveSurveyRows": h["rows"], "source": "historical DNR catch records (exact ID join)", "catchProbability": None})
    stats = {"unambiguousMetadataLakes": len(by_id), "candidateLakes": len(records), "acceptedPositiveSurveyRows": sum(r["positiveSurveyRows"] for r in catalog), "rejections": dict(rejected)}
    return records, catalog, stats

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--metadata", default="attached_assets/LAKE_METADATA_2024.xls")
    ap.add_argument("--catch", default="attached_assets/GLOBAL_CATCH_FILE.CSV")
    ap.add_argument("--out", default="data")
    a = ap.parse_args()
    import pandas as pd
    metadata = pd.read_excel(a.metadata, dtype=str, keep_default_na=False).to_dict("records")
    with open(a.catch, encoding="utf-8-sig", newline="") as f:
        lakes, catalog, stats = build(metadata, csv.DictReader(f))
    provenance = {"status": "candidate", "sources": [{"path": str(Path(p)), "sha256": sha256(p)} for p in (a.metadata, a.catch)], "review": "Automated exact DOW/ID join and positive historical catch evidence; candidate only, independent identity/data/license review required before mainnet."}
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for filename, obj in [
        ("lake-candidates.json", {"schema": "mlc-reviewed-lakes-v1", "provenance": provenance, "lakes": lakes}),
        ("lake-catalog.json", {"schema": "mlc-lake-catalog-v1", "provenance": provenance, "lakes": catalog}),
        ("lake-catalog-audit.json", {"provenance": provenance, **stats}),
    ]:
        (out / filename).write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(stats, indent=2))

if __name__ == "__main__":
    main()
