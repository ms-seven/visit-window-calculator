<div align="center">

<a href="https://github.com/ms-seven/visit-window-calculator/blob/main/README.md"><img src="https://img.shields.io/badge/EN-English-2ea043?style=for-the-badge" alt="English" /></a>
<a href="https://github.com/ms-seven/visit-window-calculator/blob/main/README_CN.md"><img src="https://img.shields.io/badge/中文-Chinese-e74c3c?style=for-the-badge" alt="中文" /></a>

# 访视窗口计算器

> 一个零依赖的 Python 命令行工具，把方案访视日程转换为受试者级别的访视窗口，自动检测超窗访视。**通过 `--lang` 完整支持中英文输出。**

[![License: MIT](https://img.shields.io/badge/License-MIT-2ea043?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.8%2B-3776ab?style=flat-square&logo=python&logoColor=white)](#环境要求)
[![Data: synthetic only](https://img.shields.io/badge/Data-synthetic%20only-blue?style=flat-square)](#合成数据)

**[▶ 项目主页](https://ms-seven.github.io/visit-window-calculator/)**——双语介绍与输出示例。

</div>

---

## 解决的问题

每份方案都定义了访视窗口（"第 4 周 ± 3 天"、"第 15 天 ± 2 天"）。乘以 50 例受试者 × 10 次访视，就是 500 个窗口要手工追踪。漏掉一个，监查时就得解释一项方案偏离。

本工具为你计算所有窗口并标记超窗访视——**支持英文或中文输出**。

---

## 功能

- **方案驱动**——在 JSON 日程文件中定义每次访视（锚点、目标日、± 容差）
- **受试者级输出**——为每位受试者生成完整访视日历
- **超窗检测**——将实际访视日期与允许窗口比对，标记违规
- **双语输出**——`--lang en|zh` 切换报告表头、状态、警告与 CSV 列名
- **双语访视名**——为每个访视加 `name_zh` 以中文显示，同时保留稳定的英文键
- **多种锚点**——支持以入组日、上次访视或固定日期为锚点
- **CSV 导出**——双语表头，可直接用于 Excel / EDC 核对
- **零依赖**——仅标准库，Python 3.8+
- **合成数据**——内置示例使用 3 位虚构受试者

---

## 快速开始

```bash
# 1. 英文演示
python3 calculator.py --demo

# 2. 中文演示
python3 calculator.py --demo --lang zh

# 3. 使用自己的文件，中文输出
python3 calculator.py \
  --schedule schedule.example.json \
  --subjects subjects.example.json \
  --actuals actual_visits.example.json \
  --lang zh

# 4. 导出双语表头 CSV
python3 calculator.py --schedule s.json --subjects p.json --lang zh --output windows.csv
```

---

## 日程格式

每次访视包含一个锚点与目标日偏移；加 `name_zh` 实现中文显示：

```json
{
  "study": "SYN-001 (synthetic demo)",
  "visits": [
    {"name": "Screening", "name_zh": "筛选", "anchor": "enrolment", "day": -7, "window": 3},
    {"name": "Baseline",  "name_zh": "基线", "anchor": "enrolment", "day": 0,  "window": 0},
    {"name": "Week 2",    "name_zh": "第 2 周", "anchor": "enrolment", "day": 14, "window": 2},
    {"name": "Week 8",    "name_zh": "第 8 周", "anchor": "previous",  "day": 28, "window": 3}
  ]
}
```

- `name`——规范的英文键（用于匹配实际访视，保持稳定）
- `name_zh`——可选的中文显示名（`--lang zh` 时显示）
- `anchor: "enrolment"`——相对入组日的偏移
- `anchor: "previous"`——相对上次访视目标日的偏移（链式）
- `day`——目标日偏移 · `window`——目标日前后允许天数

---

## 受试者 / 实际访视

受试者：`{"subjects": [{"id": "001-001", "enrolment_date": "2026-01-12"}]}`

实际访视引用规范的英文 `name`：
`{"visits": [{"subject": "001-001", "visit": "Week 2", "actual_date": "2026-01-26"}]}`

---

## 输出示例（中文）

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

## 合成数据

所有内置文件仅含**虚构受试者与日期**，不含任何真实试验、受试者或申办方数据。

---

## 环境要求与测试

Python 3.8+；无第三方依赖。

```bash
python3 -m unittest discover -s tests -v
```

---

## 作者

**77（Ms. Seven）**——CRC 主管，10+ 年多中心试验、GCP 合规与数据完整性经验。

- GitHub: [@ms-seven](https://github.com/ms-seven)
- 个人站点: [ms-seven.github.io](https://ms-seven.github.io)
- 相关项目: [临床试验术语表](https://github.com/ms-seven/clinical-trial-glossary) · [试验运营看板](https://github.com/ms-seven/trial-dashboard-demo)

---

## 许可

MIT
