# Data Layer Decisions

> Generated: YYYY-MM-DD HH:MM
> Task: [short task name]

## Dataset Choices

| Dataset | Why Chosen | Why Not Chosen Alternatives |
|---------|-----------|----------------------------|
| Sentinel-2 SR | 10m 免费 / 高时频 / 多光谱 | Landsat (30m 太粗) / Planet (付费) |
| Dynamic World | 10m 实时 / 9 类 | FROM-GLC10 (10m 但只有 2017 一期) |
| Esri LULC 10m | 10m 高精度 | GlobeLand30 (30m) |
| ... | ... | ... |

## Band Selection

| Band | Wavelength | Use | Why |
|------|-----------|-----|-----|
| B2 (Blue) | 490nm | EVI | 必需 |
| B4 (Red) | 665nm | NDVI/EVI | 必需 |
| B8 (NIR) | 842nm | NDVI/EVI | 必需 |
| B11 (SWIR1) | 1610nm | NDBI/SAVI | 城市不透水面区分 |
| B12 (SWIR2) | 2190nm | - | (not used) |

## Pre-processing Decisions

| Decision | Value | Reason |
|----------|-------|--------|
| Cloud masking | QA60 + SCL | 双层保险 |
| Cloud threshold | 40% | 太严会丢数据,太松有云 |
| Composite method | median | 抗云 + 抗异常值 |
| Temporal window | 4-10 月 (growing season) | 植被差异最大 |
| Scaling | ÷10000 (BOA) | Sentinel-2 L2 标准 |
| SCL masking | 4/5/6 (veg/bare/water) | 仅保留 land classes |

## Label Strategy

| Aspect | Decision | Reason |
|--------|----------|--------|
| Label source | DW + Esri 双源 | 单一源有偏差 |
| Agreement threshold | >=2/2 (both must have label) | 高置信 |
| Class system | 8 类 (tree/shrub/grass/wetland/imp/water/crop/bare) | 城市森林需求 |
| DW remap | [5,0,2,3,6,1,4,7] | 本地类别映射 |
| Esri remap | `img==1?5:...:255` | 同上 |

## Train/Val/Test Split

| Split | Source | N | seed |
|-------|--------|---|------|
| Train | DW+Esri 双源 | 5000 | 42 |
| Val | DW+Esri 双源 (独立 sample) | 2000 | 9999 |
| Test | 人工标注 | 400-500 | manual |

## Validation Strategy

| Method | Use | Reason |
|--------|-----|--------|
| OA / Kappa | 总体精度 | 标准 |
| Per-class F1 | 类别平衡性 | 避免偏向大类 |
| Confusion matrix | 错分类分析 | 决策依据 |
| Independent test set | 防弱标签循环论证 | 科学严谨 |

## Export Decisions

| Decision | Value | Reason |
|----------|-------|--------|
| Target | EE Asset | 大区域 / 复用 |
| Tile size | 50km | 平衡粒度与稳健 |
| dtype | Float32 | 兼容性 |
| maxPixels | 1e13 | 默认 1e8 不够 |
| Mosaic method | mosaic() (last takes precedence) | tile 间无 overlap |

## References

- [Paper 1] - 方法论
- [Paper 2] - 数据集
- [Doc link] - 官方文档
