# 数据语义速查 (动笔之前必看)

> v3.5 引用文档 — 配合主 SKILL.md §6 使用
> 核心: LLM 写 GEE 代码的"语法对但科学错"最常出在这里

每个数据集使用前必须确认 5 项:
1. **Scale** (像素大小)
2. **Unit** (物理量)
3. **dtype** (存储类型)
4. **Scale factor / offset** (缩放因子)
5. **QA/Mask** (质量标记)

## 光学影像

| 数据集 | Scale | Unit | dtype | 缩放 | QA/Mask |
|--------|-------|------|-------|------|---------|
| Sentinel-2 SR (`S2_SR_HARMONIZED`) | 10-60m | 反射率×10000 | Int16 | ÷10000 (BOA) | `QA60` (云) + `SCL` (场景分类) |
| Landsat 8/9 L2 | 30m | 反射率×0.000027 + -0.2 | Int16 | `×0.000027 - 0.2` | `QA_PIXEL` bitmask |
| Sentinel-3 OLCI | 300m | 反射率×10000 | Int16 | ÷10000 | 无 |
| MODIS (MCD12Q1) | 500m | Class | Int8 | 无 | 内置 17 类 |

## 土地覆被产品 (弱标签/样本迁移)

| 数据集 | Scale | Unit | dtype | 缩放 | 备注 |
|--------|-------|------|-------|------|------|
| Dynamic World | 10m | Class (0-8) | Byte | 无 | 9 类: water/trees/grass/... |
| Esri LULC 10m | 10m | Class (1-11) | Byte | 无 | 10 类 |
| WorldCover 2021 | 10m | Class (10-100) | Byte | 无 | 11 类 |
| FROM-GLC10 | 10m | Class (10-100) | Byte | 无 | 10 类, Chen et al. 2019 |
| GlobeLand30 | 30m | Class (10-100) | Byte | 无 | 长期对比 (2000/2010/2020) |
| GLC_FCS30 | 30m | Class | Byte | 无 | 时序 2015-2022 |

## SAR (微波)

| 数据集 | Scale | Unit | dtype | 缩放 |
|--------|-------|------|-------|------|
| Sentinel-1 GRD | 10m | σ⁰ (linear) | Float32 | log 转换: `10 * log10(img)` |
| ALOS PALSAR | 25m | γ⁰ | Int16 | 需查表 |

## DEM / 地形

| 数据集 | Scale | Unit | dtype |
|--------|-------|------|-------|
| Copernicus DEM GLO30 | 30m | 高程 (m) | Int16 |
| SRTM v3 | 30m | 高程 (m) | Int16 |
| ASTER GDEM | 30m | 高程 (m) | Int16 |

## 指数计算注意

| 指数 | 公式 | 数据要求 | 陷阱 |
|------|------|---------|------|
| NDVI | (NIR-RED)/(NIR+RED) | 反射率 Float | 分母 = 0 时 NaN,需 `unmask(0)` |
| NDBI | (SWIR-NIR)/(SWIR+NIR) | 反射率 Float | 注意是 SWIR-**NIR**,不是 NIR-SWIR |
| BI | (2×SWIR/(SWIR+NIR)) | 反射率 Float | 多数教程抄错,见 §7 误区 |
| EVI | 2.5×(NIR-RED)/(NIR+6×RED-7.5×BLUE+1) | 反射率 Float | 需要 BLUE 波段 |
| SAVI | 1.5×(NIR-RED)/(NIR+RED+0.5) | 反射率 Float | 适用于稀疏植被 |
| NBR | (NIR-SWIR2)/(NIR+SWIR2) | 反射率 Float | 火灾/扰动检测 |

## 类别型数据 Export 陷阱

**最常见的 Export 错误**:

```
Exported bands must have compatible data types; 
found inconsistent types: Float32 and Byte
```

**修复**:
```python
# ❌ Float 索引 + Byte 掩膜混合
bad_export = ndvi.addBands(water_mask)  # ndvi=Float, water_mask=Byte

# ✅ 方案 1: 全部 toFloat (适合连续值分析)
good_export = ndvi.addBands(water_mask.toFloat())

# ✅ 方案 2: 分类图保持 Byte, 索引图保持 Float, 分两个 task 导出
task1 = ee.batch.Export.image.toAsset(image=ndvi, ...)
task2 = ee.batch.Export.image.toAsset(image=water_mask, ...)

# ✅ 方案 3: 用 updateMask 替代 addBands (mask 不出现在波段中)
masked = ndvi.updateMask(water_mask)
```

## 常见错误表

| 错误 | 原因 | 修复 |
|------|------|------|
| `Image.classify: No data was found in training` | 样本点无 label | 检查弱标签 mask + agreement 阈值 |
| `Image.reduceRegion: Can't compute mean for type Byte` | 试图对 Byte 求 mean | `.toFloat()` 后 reduce |
| `Computed object is too large` | reduceRegion 范围太大 | 缩小 region + `bestEffort=True` |
| `Too many (object) aggregations` | reduceRegion 调用次数过多 | 用 aggregate_* 替代 |

## 验证数据集的代码模板

```python
def verify_dataset(image: ee.Image, name: str):
    """快速验证数据集的元信息"""
    print(f"\n=== {name} ===")
    print(f"Bands: {image.bandNames().getInfo()}")
    props = image.propertyNames().getInfo()
    print(f"Properties: {[p for p in props if any(k in p.upper() for k in ['SCALE', 'OFFSET', 'BIT', 'TYPE', 'UNIT'])]}")
    # 采样一点
    sample = image.sample(region=ee.Geometry.Point([116.4, 39.9]), scale=10, numPixels=1).first().getInfo()
    print(f"Sample: {sample['properties']}")
```

## 来源

- 官方文档: https://developers.google.com/earth-engine/datasets
- 借鉴: geemu-skill/references/data_layer.md
