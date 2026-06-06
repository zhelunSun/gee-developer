# 城市森林制图 GEE 工作流详解

> v2.0 引用文档 — 配合主 SKILL.md §8 使用
> 来源: Chen et al. 2019 (FROM-GLC10) + Belgiu & Drăguț 2016 (RF) + Gorelick et al. 2017 (GEE) + 北京 16,000 km² 实战

## 1. 端到端 Pipeline

```
阶段 0: 数据准备
  ├── Sentinel-2 SR (B2-B12, 10m) — 2025 生长季 (4-10月)
  ├── Dynamic World (10m, 2015-) — 弱标签主源
  ├── Esri LULC 10m TS (2017-) — 弱标签辅源
  ├── FROM-GLC10 (2017, 10m) — 样本迁移基准
  ├── GlobeLand30 (2020, 30m) — 独立验证
  └── SRTM DEM (30m) — 地形特征

阶段 1: 弱标签生成
  ├── DW remap (8 类) + Esri remap (8 类)
  ├── 双源 agreement mask (>=2/2)
  └── Mode 投票生成最终弱标签

阶段 2: 样本采集
  ├── 训练集: 5000 随机点 (scale=30, seed=42)
  ├── 验证集: 2000 随机点 (seed=9999)
  └── 独立测试集: 400-500 人工标注 (scale=10)

阶段 3: 特征工程
  ├── 光谱波段: B2-B12 (10 个)
  ├── 指数: NDVI/NDWI/NDBI/EVI/SAVI/BSI
  ├── 纹理: GLCM contrast/dissimilarity/entropy
  ├── 时序: 12 月 × 6 指数 (72 维)
  └── 简化版总: ~92 特征; 完整版: + SAR + 物候 + 地形

阶段 4: 训练 + 分类
  ├── RF 参数: NT=500, minLeafPopulation=5, bagFraction=0.632
  ├── train on 训练集
  ├── classify on 全区域 (scale=10)
  └── uncertainty estimation (RF 自带)

阶段 5: 后处理
  ├── mode filter (3x3) 去噪
  ├── 最小斑块去除 (< 1 ha)
  ├── 接边平滑 (boundary clean)
  └── 验证 + 不确定性图输出

阶段 6: Export
  ├── toAsset (分块 coveringGrid 50km)
  ├── mosaic 拼接
  └── toDrive (最终 GeoTIFF)
```

## 2. 8 类体系

```python
CLASS_MAPPING = {
    0: "Tree",          # 乔木 — 核心类
    1: "Shrub",         # 灌木
    2: "Grass",         # 草地
    3: "Wetland",       # 湿地
    4: "Impervious",    # 不透水面
    5: "Water",         # 水体
    6: "Cropland",      # 农田
    7: "Bare",          # 裸地
}
```

## 3. 弱标签 Remap 字典

**DW 编码 (8 类) → 本地 8 类**:
```python
# DW 原编码: 0=water, 1=trees, 2=grass, 3=flooded_vegetation,
#            4=crops, 5=shrub_and_scrub, 6=built, 7=bare
DW_TO_LOCAL = {0: 5, 1: 0, 2: 2, 3: 3, 4: 6, 5: 1, 6: 4, 7: 7}
```

**Esri 编码 (10 类) → 本地 8 类**:
```python
# Esri: 1=water, 2=trees, 4=flooded, 5=crops, 7=built, 8=bare, 9=ice/snow, 10=clouds, 11=rangeland
ESRI_EXPR = "img==1?5:img==2?0:img==4?3:img==5?6:img==7?4:img==8?7:255"
# → 5=water, 0=tree, 3=wetland, 6=crop, 4=impervious, 7=bare
# 255 = 未知 (从样本中排除)
```

**FROM-GLC10 编码 → 本地 8 类**:
```python
# FROM-GLC10: 10=cropland, 20=forest, 30=grass, 40=shrub, 50=wetland,
#             60=water, 70=impervious, 80=bare, 90=ice/snow, 100=cloud
FROM_GLC_TO_LOCAL = {10: 6, 20: 0, 30: 2, 40: 1, 50: 3, 60: 5, 70: 4, 80: 7, 90: 7, 100: 7}
```

## 4. 评估指标速查

| 指标 | 公式 | 含义 |
|------|------|------|
| OA (Overall Accuracy) | (TP+TN)/(TP+TN+FP+FN) | 总正确率 |
| Kappa | (OA - Pe) / (1 - Pe) | 剔除偶然一致性 |
| PA (Producer's) | TP / (TP+FN) | 列方向 — 真实类被检出率 |
| UA (User's) = Recall | TP / (TP+FP) | 行方向 — 预测类可信度 |
| F1 | 2×PA×UA/(PA+UA) | PA 和 UA 的调和平均 |
| IoU | TP / (TP+FP+FN) | 交并比 — 比 F1 更严格 |

**GEE API**:
- `cm.accuracy()` → OA
- `cm.kappa()` → Kappa
- `cm.producersAccuracy().get([class_id])` → PA (列)
- `cm.consumersAccuracy().get([class_id])` → UA (行)

## 5. 文献依据

- **Chen et al. 2019**: FROM-GLC10: 10 m resolution global land cover classification. *Science Bulletin*. [DOI: 10.1016/j.scib.2019.03.002]
- **Belgiu & Drăguț 2016**: Random forest in remote sensing: A review of applications and future directions. *ISPRS Journal of Photogrammetry and Remote Sensing*.
- **Gorelick et al. 2017**: Google Earth Engine: Planetary-scale geospatial analysis for everyone. *Remote Sensing of Environment*.
- **Brown et al. 2022**: Dynamic World, Near real-time global 10 m land use land cover mapping. *Scientific Data*.
- **Karra et al. 2021**: Global land use / land cover with Sentinel-2 and deep learning. *ISPRS Congress*.
