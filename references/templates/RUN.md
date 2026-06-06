# Run Log

> Generated: YYYY-MM-DD HH:MM
> Task: [short task name]
> Project ID: ee-your-project

## Objective
[1-2 sentences describing what this run does]

## Inputs

### AOI
- Source: FAO/GAUL/2015/level1
- Name: ADM1_NAME = "..."
- Complexity: simple/medium/complex
- Simplification: maxError=100 (or null)

### Temporal Window
- Start: YYYY-MM-DD
- End: YYYY-MM-DD
- Reason: [why this window?]

### Scale
- Spatial: 10m (or 30m, etc.)
- Projection: EPSG:4326 (or UTM)
- Reason: [why this scale?]

## Datasets

| Dataset | ID | Use |
|---------|-----|-----|
| Sentinel-2 SR | `COPERNICUS/S2_SR_HARMONIZED` | 主数据 |
| Dynamic World | `GOOGLE/DYNAMICWORLD/V1` | 弱标签 |
| ... | ... | ... |

## Parameters

| Parameter | Value | Note |
|-----------|-------|------|
| numberOfTrees | 500 | RF 标准 |
| tileScale | 16 | 大区域 |
| scale | 10 | Export |
| ... | ... | ... |

## Steps Executed

1. `ee.Initialize(project="...")` — OK
2. S2 collection filter (date, bounds, cloud) — N images
3. Weak labels generation (DW + Esri agreement >=2)
4. Sample N points
5. Train RF
6. Classify
7. Export to Asset (K tiles, coveringGrid 50km)

## Output

- Asset: `projects/.../assets/...`
- Tiles: N tiles
- Resolution: 10m
- Total pixels: ~X B
- File size: ~X GB (estimated)

## Issues Encountered

- None / [list any]

## Reproducibility

```bash
# To reproduce this run:
python scripts/check_local_environment.py --project <PROJECT_ID>
python code.py --dry-run
python code.py --export
```

## Citations

- [List any papers/data sources used]
