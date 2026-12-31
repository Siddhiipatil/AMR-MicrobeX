# BV-BRC genome AMR (lab-method records)

- Operator: Siddhi Patil. Reviewer: Kshitij Jaiswal.
- Retrieved: 2026-12-31, finished 07:01 UTC (12:31 IST).
- Source: https://www.bv-brc.org/api/genome_amr/
- Script: scripts/bvbrc_lab.py
- Filter: public=true AND evidence="Laboratory Method". No organism filter.
- Paging: sort by id, then records with id greater than the last one.
- File: data/raw/bvbrc/bvbrc_genome_amr_lab_20261231.jsonl (not committed)
- Size: 832,990,427 bytes. Rows: 1,537,259. Unique genomes: 143,588.
- SHA-256: a7954c22c4e0c6e3ac7f4ea59318aacdbe0b2a7313e839a03238c7818206bfba

## Columns requested
id, genome_id, genome_name, taxon_id, antibiotic, resistant_phenotype, evidence,
source, laboratory_typing_method, laboratory_typing_method_version,
laboratory_typing_platform, measurement, measurement_sign, measurement_unit,
measurement_value, testing_standard, testing_standard_year, pmid, vendor,
date_inserted, date_modified, public

## Data quality
- Missing resistant_phenotype: 665,684 (43.3%).
- Missing testing_standard: 599,228 (39.0%).
- Missing measurement_value: 585,193 (38.1%).
- Non-numeric measurement_value: 33,670.
- Phenotypes: Susceptible 560,939; Resistant 282,010; Intermediate 25,138;
  Nonsusceptible 3,355; other values are rare.
- testing_standard has case variants (CLSI/clsi, EUCAST/eucast).

## Differences from the playbook
- FTPS (port 21) was unreachable, so the HTTPS API was used.
- Only lab-method records were taken; computational predictions are excluded.
- genome_summary is pending, so host, country, collection date and the
  key-overlap check are not yet available.

## Reuse terms
No explicit licence text located. BV-BRC requests citation
(doi:10.1093/nar/gkac1003). Terms to be confirmed before redistribution.
