#!/usr/bin/env python3
"""
Visit Window Calculator / 访视窗口计算器
========================================

Turn a protocol visit schedule into subject-level visit windows and detect
out-of-window visits. Standard library only (Python 3.8+).

将方案访视日程转换为受试者级别的访视窗口，并检测超窗访视。
仅依赖标准库（Python 3.8+）。

All bundled example data is SYNTHETIC. No real subject or trial data is used.
所有内置示例数据均为合成数据，不含真实受试者或试验数据。

Usage / 用法:
  python3 calculator.py --demo
  python3 calculator.py --demo --lang zh
  python3 calculator.py --schedule s.json --subjects p.json --lang zh

Author: Ms. Seven (https://github.com/ms-seven)
License: MIT
"""

import argparse
import csv
import json
import sys
from datetime import date, timedelta
from pathlib import Path

# --------------------------------------------------------------------------
# Bilingual strings / 双语文案
# --------------------------------------------------------------------------

I18N = {
    "en": {
        "title": "VISIT WINDOW CHECK",
        "subject": "Subject", "visit": "Visit", "window": "Window",
        "actual": "Actual", "status": "Status", "anchor": "Anchor",
        "target": "Target", "deviation": "Deviation(d)",
        "OK": "OK", "OUT OF WINDOW": "OUT OF WINDOW",
        "NOT DONE": "NOT DONE", "PLANNED": "PLANNED",
        "warn_out": "%d out-of-window visit(s) detected — log as a protocol deviation if confirmed.",
        "all_ok": "All recorded visits are within window.",
        "csv_written": "CSV written to: %s (%d rows)",
        "demo": "Running DEMO with synthetic data (no real subjects)...\n",
        "error": "ERROR: %s",
        "tip": "Tip: use --demo to see it work with synthetic data.",
        "description": "Calculate protocol visit windows and detect out-of-window visits (EN / 中文).",
        "h_schedule": "Protocol schedule JSON file",
        "h_subjects": "Subjects JSON file",
        "h_actuals": "Actual visit dates JSON file (optional)",
        "h_output": "Write results to CSV instead of console",
        "h_demo": "Run with bundled synthetic example data",
        "h_lang": "Output language: en or zh (default: en)",
        "bad_date": "Invalid date '%s' — expected YYYY-MM-DD",
        "bad_window": "Window for '%s' cannot be negative",
        "no_file": "File not found: %s",
        "bad_json": "Invalid JSON in %s: %s",
    },
    "zh": {
        "title": "访视窗口核查",
        "subject": "受试者", "visit": "访视", "window": "窗口",
        "actual": "实际日期", "status": "状态", "anchor": "锚点",
        "target": "目标日", "deviation": "偏差(天)",
        "OK": "正常", "OUT OF WINDOW": "超窗",
        "NOT DONE": "未完成", "PLANNED": "计划",
        "warn_out": "检测到 %d 次超窗访视——如确认属实，请按方案偏离记录。",
        "all_ok": "所有已记录访视均在窗口内。",
        "csv_written": "CSV 已写入：%s（%d 行）",
        "demo": "使用合成数据运行演示（无真实受试者）...\n",
        "error": "错误：%s",
        "tip": "提示：使用 --demo 查看合成数据运行效果。",
        "description": "计算方案访视窗口并检测超窗访视（支持中英文）。",
        "h_schedule": "方案访视日程 JSON 文件",
        "h_subjects": "受试者 JSON 文件",
        "h_actuals": "实际访视日期 JSON 文件（可选）",
        "h_output": "将结果写入 CSV 而非控制台",
        "h_demo": "使用内置合成示例数据运行",
        "h_lang": "输出语言：en 或 zh（默认 en）",
        "bad_date": "无效日期 '%s'——应为 YYYY-MM-DD",
        "bad_window": "'%s' 的窗口不能为负数",
        "no_file": "文件未找到：%s",
        "bad_json": "%s 中的 JSON 无效：%s",
    },
}

# 模块级当前语言，供底层函数生成双语错误信息（默认 en，测试直接调用不受影响）
_CURRENT_LANG = "en"


def _t(key, lang=None):
    """取当前语言的文案。"""
    l = lang or _CURRENT_LANG
    return I18N.get(l, I18N["en"]).get(key, I18N["en"].get(key, key))


# --------------------------------------------------------------------------
# Core date logic
# --------------------------------------------------------------------------

def parse_date(value):
    """Parse an ISO-8601 date string (YYYY-MM-DD). / 解析 ISO-8601 日期。"""
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value).strip())
    except ValueError as exc:
        raise ValueError(_t("bad_date") % value) from exc


def _visit_name(visit, lang=None):
    """Return the visit display name in the requested language."""
    l = lang or _CURRENT_LANG
    if l == "zh" and visit.get("name_zh"):
        return visit["name_zh"]
    return visit["name"]


def compute_windows(schedule, enrolment_date, lang=None):
    """
    Compute visit windows for one subject.

    Returns a list of dicts:
      {name, name_zh, anchor, target, window, start, end}
    where start/end are the allowed date range (inclusive).

    `name` is always the English key (used for matching actuals and CSV
    stability); `name_zh` is the optional Chinese display name. The display
    layer picks the right one via _display_name().

    Anchor semantics:
      * "enrolment" -> offset from enrolment date (fixed reference)
      * "previous"  -> offset from the PREVIOUS VISIT'S TARGET date (chained)
      * a date string -> offset from that fixed calendar date
    """
    enrolment = parse_date(enrolment_date)
    results = []
    prev_target = None

    for visit in schedule.get("visits", []):
        name = visit["name"]                       # canonical English key
        name_zh = visit.get("name_zh", "")
        anchor = str(visit.get("anchor", "enrolment")).lower()
        day = int(visit.get("day", 0))
        window = int(visit.get("window", 0))
        if window < 0:
            raise ValueError(_t("bad_window") % name)

        if anchor == "enrolment":
            base = enrolment
        elif anchor == "previous":
            base = prev_target if prev_target is not None else enrolment
        else:
            base = parse_date(anchor)

        target = base + timedelta(days=day)
        start = target - timedelta(days=window)
        end = target + timedelta(days=window)

        results.append({
            "name": name,
            "name_zh": name_zh,
            "anchor": anchor,
            "target": target,
            "window": window,
            "start": start,
            "end": end,
        })
        prev_target = target

    return results


def check_actual(windows, actuals_for_subject):
    """
    Compare actual visit dates against computed windows.

    actuals_for_subject: dict {visit_name: actual_date}
    Returns list of rows with status and deviation days.
    Status codes stay in English for logic; translate at display time.
    """
    rows = []
    for w in windows:
        actual_raw = actuals_for_subject.get(w["name"])
        if not actual_raw:
            rows.append({
                "visit": w["name"], "name_zh": w.get("name_zh", ""),
                "start": w["start"], "end": w["end"],
                "target": w["target"], "actual": None,
                "status": "NOT DONE", "deviation": None,
            })
            continue
        actual = parse_date(actual_raw)
        if actual < w["start"]:
            deviation = (actual - w["start"]).days          # negative
            status = "OUT OF WINDOW"
        elif actual > w["end"]:
            deviation = (actual - w["end"]).days            # positive
            status = "OUT OF WINDOW"
        else:
            deviation = 0
            status = "OK"
        rows.append({
            "visit": w["name"], "name_zh": w.get("name_zh", ""),
            "start": w["start"], "end": w["end"],
            "target": w["target"], "actual": actual,
            "status": status, "deviation": deviation,
        })
    return rows


# --------------------------------------------------------------------------
# Loaders
# --------------------------------------------------------------------------

def load_json(path):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(_t("no_file") % path)
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(_t("bad_json") % (path, exc)) from exc


def build_actuals_index(data):
    """Turn actual_visits json into {subject_id: {visit: date}}."""
    index = {}
    for rec in data.get("visits", []):
        index.setdefault(rec["subject"], {})[rec["visit"]] = rec["actual_date"]
    return index


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------

def _display_status(code, lang):
    return _t(code, lang)


def _display_name(row, lang):
    """Pick the localized visit name for display."""
    if lang == "zh" and row.get("name_zh"):
        return row["name_zh"]
    return row["visit"]


def write_csv(path, records, lang=None):
    """Write a flat visit-window table to CSV (bilingual headers)."""
    l = lang or _CURRENT_LANG
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fields_en = ["subject", "visit", "anchor", "target", "window",
                 "start", "end", "actual", "status", "deviation_days"]
    if l == "zh":
        fields = ["受试者", "访视", "锚点", "目标日", "窗口天数",
                  "窗口起", "窗口止", "实际日期", "状态", "偏差天数"]
    else:
        fields = fields_en
    with path.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.writer(fh)
        writer.writerow(fields)
        for r in records:
            writer.writerow([
                r["subject"],
                _display_name(r, l),
                r["anchor"],
                r["target"].isoformat(),
                r["window"],
                r["start"].isoformat(),
                r["end"].isoformat(),
                r["actual"].isoformat() if r.get("actual") else "",
                _display_status(r.get("status", ""), l),
                r.get("deviation", "") if r.get("deviation") is not None else "",
            ])


def print_report(study, all_rows, lang=None):
    """Print a human-readable console report (bilingual)."""
    l = lang or _CURRENT_LANG
    print("%s — %s" % (_t("title", l), study))
    print("=" * 62)
    print("%-10s %-14s %-25s %-12s %s" % (
        _t("subject", l), _t("visit", l), _t("window", l),
        _t("actual", l), _t("status", l)))
    print("-" * 62)
    out_of_window = 0
    for r in all_rows:
        win = "%s → %s" % (r["start"].isoformat(), r["end"].isoformat())
        actual = r["actual"].isoformat() if r.get("actual") else "-"
        code = r.get("status", "")
        status = _display_status(code, l)
        if code == "OUT OF WINDOW":
            out_of_window += 1
            dev = r.get("deviation", 0)
            status = "%s (%+dd)" % (status, dev)
        print("%-10s %-14s %-25s %-12s %s" % (
            r["subject"], _display_name(r, l), win, actual, status))
    print("-" * 62)
    if out_of_window:
        print("⚠  " + _t("warn_out", l) % out_of_window)
    else:
        print("✓  " + _t("all_ok", l))
    return out_of_window


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def run(schedule_path, subjects_path, actuals_path=None, output=None, lang="en"):
    global _CURRENT_LANG
    _CURRENT_LANG = lang if lang in I18N else "en"
    schedule = load_json(schedule_path)
    subjects_data = load_json(subjects_path)
    study = schedule.get("study", "Untitled study")

    actuals_index = {}
    if actuals_path:
        actuals_index = build_actuals_index(load_json(actuals_path))

    all_rows = []
    for subject in subjects_data.get("subjects", []):
        sid = subject["id"]
        windows = compute_windows(schedule, subject["enrolment_date"], lang)
        if actuals_path:
            rows = check_actual(windows, actuals_index.get(sid, {}))
        else:
            rows = [{
                "visit": w["name"], "name_zh": w.get("name_zh", ""),
                "start": w["start"], "end": w["end"],
                "target": w["target"], "actual": None,
                "status": "PLANNED", "deviation": None,
                "anchor": w["anchor"], "window": w["window"],
            } for w in windows]
        for r in rows:
            r["subject"] = sid
            r.setdefault("anchor", next(
                (w["anchor"] for w in windows if w["name"] == r["visit"]), ""))
            r.setdefault("window", next(
                (w["window"] for w in windows if w["name"] == r["visit"]), 0))
        all_rows.extend(rows)

    if output:
        write_csv(output, all_rows, lang)
        print(_t("csv_written", lang) % (output, len(all_rows)))
    else:
        print_report(study, all_rows, lang)
    return all_rows


def demo(lang="en"):
    """Run with the bundled synthetic example files."""
    here = Path(__file__).resolve().parent
    print(_t("demo", lang))
    return run(
        here / "schedule.example.json",
        here / "subjects.example.json",
        here / "actual_visits.example.json",
        lang=lang,
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=I18N["en"]["description"])
    parser.add_argument("--schedule", help=I18N["en"]["h_schedule"])
    parser.add_argument("--subjects", help=I18N["en"]["h_subjects"])
    parser.add_argument("--actuals", help=I18N["en"]["h_actuals"])
    parser.add_argument("--output", help=I18N["en"]["h_output"])
    parser.add_argument("--demo", action="store_true", help=I18N["en"]["h_demo"])
    parser.add_argument("--lang", choices=["en", "zh"], default="en",
                        help=I18N["en"]["h_lang"])
    args = parser.parse_args(argv)

    try:
        if args.demo:
            demo(args.lang)
        elif args.schedule and args.subjects:
            run(args.schedule, args.subjects, args.actuals, args.output, args.lang)
        else:
            parser.print_help()
            print("\n" + I18N[args.lang]["tip"])
    except (FileNotFoundError, ValueError, KeyError) as exc:
        print(I18N[args.lang]["error"] % exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
