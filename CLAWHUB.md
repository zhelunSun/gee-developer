# GEE Developer — ClawHub Listing

**Slug:** `earth-engine`
**Display Name:** Earth Engine Developer
**Version:** 3.5.0
**License:** MIT
**Author:** PandaBro666

---

## One-Line Pitch

A research-flow assistant for Google Earth Engine (GEE) Python API — enforces methodology discipline before code, ships verified utilities for execution.

---

## What It Does

GEE Developer is a three-stage skill for writing **scientifically correct** GEE code:

- **Before coding** — Research Design 3 decisions (Study Area / Analysis Scale / Output Target), environment self-check, data semantics verification
- **During coding** — Importable utilities (Task/Drive/Asset), 6-error decision tree, 8 performance principles
- **After coding** — Output artifacts (RUN.md, DATA_LAYER.md) for reproducibility

It addresses the most common LLM failure mode: **code that runs but is scientifically wrong** (e.g., `Float` + `Byte` mixed band dtype, wrong cloud mask band, missing data semantics).

---

## When to Use

- Land cover classification (urban forest, agriculture, water, etc.)
- Change detection and time series analysis
- Vegetation index computation (NDVI, EVI, NBR, etc.)
- Export workflows to Google Drive / EE Asset / local GeoTIFF
- Debugging "GEE task failed" with cryptic error messages

---

## Quick Start

```bash
# 1. Check environment (mandatory first step)
python scripts/check_local_environment.py --project ee-your-project

# 2. Read SKILL.md for the 3-decision gate
# 3. Read references/ as needed

# 4. Use the importable utilities
from references.utils import ee_init, task_summary, task_check, asset_exists
```

---

## Tags

`google-earth-engine` `gee` `remote-sensing` `geospatial` `land-cover-classification` `earth-observation` `research-methodology` `agent-tools`

---

## Links

- **Repository:** https://github.com/PandaBro666/earth-engine
- **English README:** [README.md](README.md)
- **中文说明:** [README_zh.md](README_zh.md)
- **Changelog:** [CHANGELOG.md](CHANGELOG.md)

---

## Design Inspirations

This skill is a synthesis of two reference skills (both MIT-licensed):

- **[Zhihong-KE/gee-python-skill](https://github.com/Zhihong-KE/gee-python-skill)**: importable `utils.py` and Task/Drive/Asset utility pattern
- **[sadassimov/geemu-skill](https://github.com/sadassimov/geemu-skill)**: 3-decision gate, environment self-check, dry-run export guard, RUN.md/DATA_LAYER.md reproducibility templates

The unique contribution of this skill is the **synthesis**: tools (Zhihong) + methodology (GEEMu) + battle-tested workflow from a real 16,000 km² Beijing urban forest mapping project.
