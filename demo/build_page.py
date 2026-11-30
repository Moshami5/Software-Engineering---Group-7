"""Build study_path_advisor_demo.html from template.html.

Fills in the recorded example answers (samples.json) and the job titles for the search
suggestions: the ESCO occupations the advisor matches against (data/occupations_clean.csv),
each with up to six of its ESCO synonyms.

    python demo/build_page.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
POPULAR = ["web developer", "software developer", "data scientist", "user interface designer",
           "accountant", "cybersecurity risk manager", "data engineer", "software architect"]


def jobs() -> list[list]:
    out = []
    with open(ROOT / "data" / "occupations_clean.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            label = row["preferredLabel"].strip()
            alts = [a.strip() for a in (row.get("altLabels") or "").replace("\n", ";").split(";")]
            alts = [a.lower() for a in alts if a and a.lower() != label.lower()][:6]
            out.append([label.lower(), alts])
    return sorted(out)


def main() -> None:
    occupations = jobs()
    known = {label for label, _ in occupations}
    missing = [p for p in POPULAR if p.lower() not in known]
    if missing:
        raise SystemExit(f"popular jobs not in the ESCO list: {missing}")
    data = {"popular": [p.lower() for p in POPULAR], "jobs": occupations}
    samples = (HERE / "samples.json").read_text(encoding="utf-8")
    page = (HERE / "template.html").read_text(encoding="utf-8")
    page = page.replace("__SAMPLES__", samples.replace("</", "<\\/"))
    page = page.replace("__OCCUPATIONS__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    (HERE / "study_path_advisor_demo.html").write_text(page, encoding="utf-8")
    print(f"wrote study_path_advisor_demo.html: {len(occupations)} jobs, {len(json.loads(samples))} samples")


if __name__ == "__main__":
    main()
