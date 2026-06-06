# GEE Developer

**A research-flow assistant for Google Earth Engine (GEE) Python API. Enforces methodology discipline before code, ships verified utilities for execution.**

[![Version](https://img.shields.io/badge/version-3.5.0-blue.svg)](./SKILL.md)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](./LICENSE)
[![中文文档](https://img.shields.io/badge/文档-中文版-orange.svg)](./README_zh.md)

---

## What It Does

GEE Developer is a three-stage skill for writing **scientifically correct** GEE code:

1. **Before coding** — Research Design 3 decisions (Study Area / Analysis Scale / Output Target), environment self-check, data semantics verification
2. **During coding** — Importable utilities (Task/Drive/Asset), error decision tree, 8 performance principles
3. **After coding** — Output artifacts (RUN.md, DATA_LAYER.md) for reproducibility

It addresses the most common LLM failure mode: **code that runs but is scientifically wrong** (e.g., `Float` + `Byte` mixed band dtype, wrong cloud mask band, missing data semantics).

---

## What Makes It Different

| Typical GEE Skill | GEE Developer |
|---|---|
| Code template library | **Research methodology enforcer** + utilities |
| Assumes project ID set | **First action: verify Project ID + env** |
| No pre-coding checks | **3-decision gate** before any code |
| `task.start()` runs immediately | **`--dry-run` by default**, `--export` opt-in |
| Single error message | **6-error decision tree** |
| `Exported bands must have compatible types` debug | **dtype unified before export** |
| No reproducibility | **RUN.md + DATA_LAYER.md templates** |

---

## When to Use

- "I need to classify land cover in Beijing"
- "Help me set up a GEE workflow for urban forest mapping"
- "Why is my GEE task failing?"
- "How do I export a multi-band image to Drive?"
- "Write me Python code to download Sentinel-2 for a study area"

---

## How to Use

```bash
# 1. Check environment (mandatory first step)
python scripts/check_local_environment.py --project ee-your-project

# 2. Read SKILL.md for the 3-decision gate
# 3. Read references/ as needed:
#    - research-design.md (3 decisions)
#    - data-semantics.md (band/unit/dtype for each dataset)
#    - export-guardrails.md (dry-run + dtype handling)
#    - land-cover-classification.md (full classification template)
#    - spatial-tiling.md (coveringGrid for large AOI)
#    - urban-forest-workflow.md (urban forest specific)

# 4. Use the importable utilities:
from references.utils import ee_init, task_summary, task_check, asset_exists
```

---

## Repository Structure

```
gee-developer/
├── SKILL.md                              282 lines (main entry)
├── scripts/
│   └── check_local_environment.py        187 lines (env self-check)
├── references/
│   ├── utils.py                          189 lines (Task/Asset/Drive utilities)
│   ├── research-design.md                139 lines (3-decision gate)
│   ├── data-semantics.md                 110 lines (dataset reference)
│   ├── export-guardrails.md              211 lines (export safety)
│   ├── land-cover-classification.md      185 lines (full template)
│   ├── spatial-tiling.md                 127 lines (coveringGrid)
│   ├── urban-forest-workflow.md          114 lines (domain-specific)
│   └── templates/
│       ├── RUN.md                         78 lines
│       └── DATA_LAYER.md                  77 lines
├── CHANGELOG.md
├── README.md                             (this file)
├── README_zh.md                          (中文版)
├── LICENSE                               (MIT)
└── .gitignore
```

---

## Design Inspirations

This skill is a synthesis of two reference skills:

- **[Zhihong-KE/gee-python-skill](https://github.com/Zhihong-KE/gee-python-skill)**: inspired the importable `utils.py` and Task/Drive/Asset utility pattern (510 lines, minimalist)
- **[sadassimov/geemu-skill](https://github.com/sadassimov/geemu-skill)**: inspired the 3-decision gate, environment self-check, dry-run export guard, and RUN.md/DATA_LAYER.md reproducibility templates

The unique contribution of this skill is **the synthesis**: tools (Zhihong) + methodology (GEEMu) + battle-tested workflow from a real 16,000 km² Beijing urban forest mapping project.

---

## License

MIT — see [LICENSE](./LICENSE).

---

## Contributing

Issues and PRs welcome at the project repository.
