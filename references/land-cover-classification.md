# Land Cover Classification — 完整模板

> v3.0 引用文档 — 配合主 SKILL.md §5 使用
> 适用: 任意区域的土地覆被分类 (8 类)

## 完整端到端模板

```python
import ee
ee.Initialize()

# ============ Config ============
AOI = ee.FeatureCollection("FAO/GAUL/2015/level1") \
    .filter(ee.Filter.eq("ADM0_CODE", 147295)) \
    .filter(ee.Filter.eq("ADM1_NAME", "Beijing Shi")).geometry()

YEAR = 2025
GROWING_SEASON_START = f"{YEAR}-04-01"
GROWING_SEASON_END = f"{YEAR}-10-31"
CLOUD_THRESHOLD = 40
SCALE = 30           # 采样分辨率
TILE_SCALE = 16      # 大区域起步值
RF_TREES = 80        # Pilot 数量 (生产用 500)
N_TRAIN = 5000
N_VAL = 2000

# ============ 1. S2 Composite ============
s2 = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED") \
    .filterDate(GROWING_SEASON_START, GROWING_SEASON_END) \
    .filterBounds(AOI) \
    .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", CLOUD_THRESHOLD))

# 核心波段 + 指数
img = s2.median().select(["B2", "B3", "B4", "B5", "B6", "B7", "B8", "B8A", "B11", "B12"])
ndvi = img.normalizedDifference(["B8", "B4"]).rename("NDVI")
ndwi = img.normalizedDifference(["B3", "B8"]).rename("NDWI")
ndbi = img.normalizedDifference(["B11", "B8"]).rename("NDBI")
composite = img.addBands([ndvi, ndwi, ndbi])

FEATURE_BANDS = ["B2", "B3", "B4", "B5", "B6", "B7", "B8", "B8A", "B11", "B12", "NDVI", "NDWI", "NDBI"]

# ============ 2. 弱标签 (DW + Esri 双源) ============
dw = ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1") \
    .filterDate(GROWING_SEASON_START, GROWING_SEASON_END) \
    .filterBounds(AOI).select("label").mode()

esri = ee.ImageCollection("projects/sat-io/open-datasets/landcover/ESRI_Global-LULC_10m_TS") \
    .filterDate(f"{YEAR}-01-01", f"{YEAR}-12-31").mosaic().select("b1")

# Remap 到本地 8 类
DW_MAP = [0, 1, 2, 3, 4, 5, 6, 7]  # 源
DW_TO_LOCAL = [5, 0, 2, 3, 6, 1, 4, 7]  # → 目标 (8 类体系)
dw_label = dw.remap(DW_MAP, DW_TO_LOCAL, 255).rename("DW")

ESRI_EXPR = "img==1?5:img==2?0:img==4?3:img==5?6:img==7?4:img==8?7:255"
esri_label = ee.Image(0).expression(ESRI_EXPR, {"img": esri}).rename("ESRI")

# Agreement ≥2/2 才用
agree = ee.Image(0).where(dw_label.neq(255), 1) \
    .add(ee.Image(0).where(esri_label.neq(255), 1)).rename("agree")
labels = ee.Image.cat([dw_label, esri_label]).reduce(ee.Reducer.mode()) \
    .updateMask(agree.gte(2)).rename("label")

# ============ 3. 训练集 (随机采样) ============
stacked = composite.addBands(labels)
train_samples = stacked.sample(
    region=AOI, scale=SCALE, numPixels=N_TRAIN,
    seed=42, tileScale=TILE_SCALE, geometries=False
)

# ============ 4. 训练 RF ============
rf = ee.Classifier.smileRandomForest(
    numberOfTrees=RF_TREES, variablesPerSplit=None,
    minLeafPopulation=5, bagFraction=0.632, seed=42
).setOutputMode("CLASSIFICATION").train(
    features=train_samples,
    classProperty="label",
    inputProperties=FEATURE_BANDS,
)

# ============ 5. 分类 ============
result = composite.classify(rf, "classification").updateMask(agree.gte(1))

# ============ 6. 验证 ============
val_samples = stacked.sample(
    region=AOI, scale=SCALE, numPixels=N_VAL,
    seed=9999, tileScale=TILE_SCALE, geometries=False
)
cm = val_samples.errorMatrix("label", "classification")
oa = cm.accuracy().getInfo()
kappa = cm.kappa().getInfo()
print(f"OA: {oa:.4f} | Kappa: {kappa:.4f}")

# Per-class F1
class_names = {0: "Tree", 1: "Shrub", 2: "Grass", 3: "Wetland",
               4: "Impervious", 5: "Water", 6: "Cropland", 7: "Bare"}
for code, name in class_names.items():
    try:
        pa = cm.producersAccuracy().get([code]).getInfo() or 0
        ua = cm.consumersAccuracy().get([code]).getInfo() or 0
        f1 = 2 * pa * ua / (pa + ua) * 100 if pa + ua > 0 else 0
        print(f"  {name:>12s}: PA={pa * 100:.1f}% UA={ua * 100:.1f}% F1={f1:.1f}%")
    except:
        pass

# ============ 7. Export (分块) ============
grid = AOI.coveringGrid("EPSG:4326", 50000)  # 50km 网格
n_tiles = grid.size().getInfo()
print(f"Exporting {n_tiles} tiles...")

for i in range(n_tiles):
    geom = ee.Feature(grid.toList(n_tiles).get(i)).geometry()
    task = ee.batch.Export.image.toAsset(
        image=result,
        description=f"lcc_tile_{i:04d}",
        assetId=f"projects/ee-your-project/assets/lcc/tile_{i:04d}",
        region=geom, scale=10, maxPixels=1e13
    )
    task.start()
```

## 8 类体系 (CLASS_MAPPING)

```python
CLASS_MAPPING = {
    0: "Tree",         # 乔木
    1: "Shrub",        # 灌木
    2: "Grass",        # 草地
    3: "Wetland",      # 湿地
    4: "Impervious",   # 不透水面
    5: "Water",        # 水体
    6: "Cropland",     # 农田
    7: "Bare",         # 裸地
}
```

## Remap 字典

**DW (8) → 本地 (8)**:
```python
# DW: 0=water, 1=trees, 2=grass, 3=flooded_vegetation,
#     4=crops, 5=shrub_and_scrub, 6=built, 7=bare
DW_TO_LOCAL = [5, 0, 2, 3, 6, 1, 4, 7]  # → water/tree/grass/wetland/crop/shrub/built/bare
```

**Esri (10) → 本地 (8)**:
```python
ESRI_EXPR = "img==1?5:img==2?0:img==4?3:img==5?6:img==7?4:img==8?7:255"
# 1=water→5, 2=trees→0, 4=flooded→3, 5=crops→6, 7=built→4, 8=bare→7
# 9,10 → 255 (排除)
```

**FROM-GLC10 → 本地 (8)**:
```python
FROM_GLC_MAP = [6, 0, 2, 1, 3, 5, 4, 7, 7, 7]  # 10,20,30,40,50,60,70,80,90,100
# 10=cropland, 20=forest, 30=grass, 40=shrub, 50=wetland, 60=water, 70=imp, 80=bare, 90/100=bare
```

## 评估指标速查

| 指标 | 公式 | GEE API |
|------|------|---------|
| OA | (TP+TN) / Total | `cm.accuracy()` |
| Kappa | (OA - Pe) / (1 - Pe) | `cm.kappa()` |
| **PA** (Producer's) | TP / (TP+FN) | `cm.producersAccuracy().get([class_id])` |
| **UA** (User's) | TP / (TP+FP) | `cm.consumersAccuracy().get([class_id])` |
| F1 | 2·PA·UA / (PA+UA) | 自行计算 |

## 常见陷阱 (与主 SKILL.md §7 互补)

- **弱标签循环论证**: 训练 + 验证都用 DW/Esri → OA 95% 自欺欺人
- **PA/UA 标签混淆**: `producersAccuracy()` ≠ UA, `consumersAccuracy()` ≠ PA
- **BI 公式错误**: 分母应为 (NIR + RED + GREEN)，不是 (SWIR + NIR)
- **Export 一次性太大**: 全区域必须 coveringGrid 分块
- **`tileScale=1` 必 OOM**: 大区域从 16 开始调

## 关键参数

| 参数 | Pilot | Production |
|------|-------|------------|
| scale | 30 | 10 (导出) |
| tileScale | 16 | 16 |
| RF numberOfTrees | 80 | 500 |
| numPixels (训练) | 2000 | 5000-10000 |
| numPixels (验证) | 500 | 2000 |
