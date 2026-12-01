<div align="center">

<a href="https://github.com/ms-seven/visit-window-calculator/blob/main/README_CN.md"><img src="https://img.shields.io/badge/中文-Chinese-e74c3c?style=for-the-badge" alt="中文" /></a>
<a href="https://github.com/ms-seven/visit-window-calculator/blob/main/README.md"><img src="https://img.shields.io/badge/EN-English-2ea043?style=for-the-badge" alt="English" /></a>

# Visit Window Calculator

> A small, dependency-free Python CLI that turns a protocol visit schedule into subject-level visit windows, with automatic out-of-window detection. **Full EN / 中文 output via `--lang`.**

[![License: MIT](https://img.shields.io/badge/License-MIT-2ea043?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.8%2B-3776ab?style=flat-square&logo=python&logoColor=white)](#requirements)
[![Data: synthetic only](https://img.shields.io/badge/Data-synthetic%20only-blue?style=flat-square)](#synthetic-data)

**[▶ Project page](https://ms-seven.github.io/visit-window-calculator/)** — bilingual overview with live sample output.

</div>

---

## The problem

Every protocol defines visit windows ("Week 4 ± 3 days", "Day 15 ± 2 days"). Multiply that by 50 subjects × 10 visits and you have 500 windows to track manually. Miss one and you have a protocol deviation to explain at monitoring.

This tool calculates all windows for you and flags visits that fall outside them — **in English or Chinese**.

---

## Features

- **Protocol-driven** — define each visit once in a JSON schedule file (anchor, target day, ± tolerance)
- **Subject-level output** — generates a complete visit calendar for every subject
- **Out-of-window detection** — compares actual visit dates against the allowed window and flags violations
- **Bilingual output** — `--lang en|zh` switches report headers, statuses, warnings and CSV columns
- **Bilingual visit names** — add `name_zh` to each visit for Chinese display while keeping a stable English key
- **Multiple anchors** — windows anchored to enrolment, to the previous visit, or to a fixed date
- **CSV export** — bilingual headers, ready for Excel / EDC reconciliation
- **Zero dependencies** — standard library only; Python 3.8+
- **Synthetic data** — bundled example uses 3 fictional subjects

---

## Quick start

```bash
# 1. Demo in English
python3 calculator.py --demo

# 2. Demo in Chinese / 中文演示
python3 calculator.py --demo --lang zh

# 3. Your own files, Chinese output
python3 calculator.py \
  --schedule schedule.example.json \
  --subjects subjects.example.json \
  --actuals actual_visits.example.json \
  --lang zh

# 4. Export CSV with bilingual headers
python3 calculator.py --schedule s.json --subjects p.json --lang zh --output windows.csv
```

---

## Schedule format

Each visit has an anchor and a target offset in days. Add `name_zh` for Chinese display:

```json
{
  "study": "SYN-001 (synthetic demo)",
  "visits": [
    {"name": "Screening",    "name_zh": "筛选",    "anchor": "enrolment", "day": -7, "window": 3},
    {"name": "Baseline",     "name_zh": "基线",    "anchor": "enrolment", "day": 0,  "window": 0},
    {"name": "Week 2",       "name_zh": "第 2 周", "anchor": "enrolment", "day": 14, "window": 2},
    {"name": "Week 8",       "name_zh": "第 8 周", "anchor": "previous",  "day": 28, "window": 3}
  ]
}
```

- `name` — canonical English key (used for matching actuals; keep it stable)
- `name_zh` — optional Chinese display name (shown when `--lang zh`)
- `anchor: "enrolment"` — offset from the subject's enrolment date
- `anchor: "previous"` — offset from the previous visit's target date (chained)
- `day` — target day offset · `window` — allowed ± days around the target

---

## Subjects / actual visits

Subjects: `{"subjects": [{"id": "001-001", "enrolment_date": "2026-01-12"}]}`

Actual visits reference the canonical English `name`:
`{"visits": [{"subject": "001-001", "visit": "Week 2", "actual_date": "2026-01-26"}]}`

---

## Sample output (中文)

```
访视窗口核查 — SYN-001 (synthetic demo / 合成演示)
==============================================================
受试者      访视        窗口                        实际日期     状态
--------------------------------------------------------------
001-003    第 8 周      2026-03-13 → 2026-03-19   2026-03-22   超窗 (+3d)
--------------------------------------------------------------
⚠  检测到 1 次超窗访视——如确认属实，请按方案偏离记录。
```

---

## Synthetic data

All bundled files contain **fictional subjects and dates only**. No real trial, subject, or sponsor data is included or implied.

---

## Requirements & tests

Python 3.8+; no third-party packages.

```bash
python3 -m unittest discover -s tests -v
```

---

## Built by

**Ms. Seven** — CRC Supervisor, 10+ years in multi-center trials, GCP compliance and data integrity.

- GitHub: [@ms-seven](https://github.com/ms-seven)
- Site: [ms-seven.github.io](https://ms-seven.github.io)
- Related: [Clinical Research Glossary](https://github.com/ms-seven/clinical-trial-glossary) · [Trial Dashboard](https://github.com/ms-seven/trial-dashboard-demo)

---

## License

MIT
