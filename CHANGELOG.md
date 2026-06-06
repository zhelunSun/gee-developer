# Changelog

All notable changes to this skill will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [3.5.0] - 2026-06-06

### Added
- `scripts/check_local_environment.py` — Environment self-check (ee, geemap, credentials, project, proxy, init)
- `references/research-design.md` — 3-decision gate (Study Area / Analysis Scale / Output Target)
- `references/data-semantics.md` — Dataset reference (band/unit/dtype/scaling/QA for 6 categories)
- `references/export-guardrails.md` — Export safety (dry-run, dtype unification, 9-item checklist)
- `references/templates/RUN.md` — Run log template
- `references/templates/DATA_LAYER.md` — Data layer decisions template
- 3 new triggers: `geemap`, `LANDSAT`, `research design`, `AOI`

### Changed
- Main `SKILL.md` restructured from "code template library" to "research methodology enforcer"
- Section §0 (黄金法则) expanded to cover 6 stages
- Section §3 (错误表) now includes `Exported bands must have compatible data types`
- Section §5 (Export 守卫) with dry-run code template

### Design Philosophy
Synthesized two reference skills:
- **Zhihong-KE/gee-python-skill** → importable `utils.py` pattern
- **sadassimov/geemu-skill** → 3-decision gate + dry-run + reproducibility templates

## [3.0.0] - 2026-06-06

### Changed
- Main SKILL.md compressed from 727 to 226 lines (-69%)
- Code templates and tools moved to `references/`
- Added importable `utils.py` (Task/Asset/Drive management)
- Added `land-cover-classification.md` (full classification template)
- Added `spatial-tiling.md` (coveringGrid strategy)
- Added `urban-forest-workflow.md` (domain-specific)

## [2.0.0] - 2026-06-06

### Added
- §0 Quick summary (golden rules)
- §8 Urban forest mapping special section (sample transfer, dual-source verification, feature engineering, RF parameters, validation set)
- §9 Common pitfalls (BI formula, PA-UA confusion, weak label circular reasoning, no independent GT, .clip() practical case)
- §10 Debug decision tree
- Trigger words expanded from 9 to 29

## [1.0.0] - 2026-06-05

### Added
- Initial version based on Beijing 16,000 km² land cover classification
- Coverage: authentication, mode decision, 5 common errors, 8 performance principles, spatial tiling, typical workflow templates
