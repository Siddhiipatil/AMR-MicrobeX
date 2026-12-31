"""BV-BRC lab-method AMR records, paged by record id, resumable."""

import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx

API = "https://www.bv-brc.org/api/genome_amr/?"
BASE = "eq(public,true),eq(evidence,%22Laboratory%20Method%22)"
FIELDS = (
    "id,genome_id,genome_name,taxon_id,antibiotic,resistant_phenotype,evidence,source,"
    "laboratory_typing_method,laboratory_typing_method_version,laboratory_typing_platform,"
    "measurement,measurement_sign,measurement_unit,measurement_value,testing_standard,"
    "testing_standard_year,pmid,vendor,date_inserted,date_modified,public"
)
OUT = Path("data/raw/bvbrc/bvbrc_genome_amr_lab_20261231.jsonl")
PART = Path(str(OUT) + ".partial")


def get(client, flt, limit):
    url = f"{API}and({flt})&select({FIELDS})&sort(+id)&limit({limit})&http_accept=application/json"
    for attempt in range(6):
        try:
            r = client.get(url)
            r.raise_for_status()
            return r.json(), r.headers.get("content-range", "")
        except (httpx.HTTPError, ValueError) as exc:
            if attempt == 5:
                raise
            print("retrying:", str(exc)[:80], flush=True)
            time.sleep(2**attempt)


def resume_point():
    count, last, good = 0, None, 0
    if PART.exists():
        with PART.open("rb") as f:
            for line in f:
                if not line.endswith(b"\n"):
                    break
                count, last, good = count + 1, line, good + len(line)
        os.truncate(PART, good)
    return count, json.loads(last)["id"] if last else None


def main():
    if OUT.exists():
        sys.exit(f"{OUT} already exists")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    count, last = resume_point()
    with httpx.Client(timeout=180) as client:
        total = int(get(client, BASE, 1)[1].split("/")[-1])
        print(f"total {total:,}; already saved {count:,}", flush=True)
        with PART.open("a", encoding="utf-8", newline="\n") as f:
            while True:
                flt = BASE + (f",gt(id,%22{last}%22)" if last else "")
                rows, _ = get(client, flt, 5000)
                if not rows:
                    break
                for row in rows:
                    if last and row["id"] <= last:
                        sys.exit("STOP: ids not increasing, paging is not working")
                    last = row["id"]
                    f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
                f.flush()
                count += len(rows)
                print(f"{count:,} / {total:,}", flush=True)
    if count != total:
        sys.exit(f"STOP: saved {count:,} but API reports {total:,}; kept {PART}")
    digest = hashlib.sha256()
    with PART.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    PART.replace(OUT)
    info = {
        "api": API,
        "filter": "public=true AND evidence=Laboratory Method",
        "paging": "sort +id, gt(id, last id)",
        "fields": FIELDS.split(","),
        "row_count": count,
        "sha256": digest.hexdigest(),
        "bytes": OUT.stat().st_size,
        "finished_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    OUT.with_suffix(".metadata.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
