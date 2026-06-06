# Research Design 三决策详解

> v3.5 引用文档 — 配合主 SKILL.md §2 使用
> 借鉴: sadassimov/geemu-skill/references/research_design.md

每个 GEE 任务动笔之前必须回答这 3 个问题:

## 1. Study Area (研究区)

### 决策点: ROI 用什么？

| 场景 | 推荐 | 备注 |
|------|------|------|
| 标准行政单元 | `FAO/GAUL/2015/level0\|1\|2` | ⚠️ GADM **不是** GEE public asset,别用 |
| 用户上传 Shapefile/GeoJSON | `geemap.shp_to_ee('path.shp')` | 先查 CRS 和 feature 数 |
| 已有 GEE Asset | `ee.FeatureCollection("projects/.../assets/...")` | 复用前人工作 |
| 自定义几何 (bbox/点) | `ee.Geometry.Rectangle/Point` | 适合探索性 |
| 大区域分块 | `coveringGrid(crs, size)` | 见 `references/spatial-tiling.md` |

### 决策点: 复杂度如何？

| 复杂度 | 判断 | 策略 |
|--------|------|------|
| 简单 | 1-3 个 feature, 无洞, 顶点数 < 1000 | 直接 filter |
| 中等 | 多 feature, 顶点数 < 10k | `simplify(maxError=100)` |
| 复杂 | 多边形有洞, multipart, 顶点数 > 10k | `simplify(maxError=500)` + `buffer(100)` |
| 超大 | AOI > 10,000 km² | bbox-first filter, exact ROI for stats only |

### 决策点: ROI 未确定时？

给用户 2-3 选项 + 推荐:

```
1. FAO GAUL 省级边界 (ADM1) — 标准但可能含海洋
2. GAUL 简化 (simplify maxError=200m) — 速度优先
3. 用户提供 SHP/GeoJSON — 灵活但需自管
```

让用户确认,不要替用户决定。

## 2. Analysis Scale (分析尺度)

### 决策点: 空间分辨率？

| 决策 | 默认 | 调整依据 |
|------|------|---------|
| 分类/制图 | 数据集 native (S2=10m) | 精度需求 ↑ → scale ↓ |
| 时序分析 | native 或更粗 (30m) | 时序长度 > 5年 → 考虑降采样 |
| 区域统计 | 100m | 精度不重要 → 速度优先 |

### 决策点: 时间窗？

| 类型 | 范围 | 适用 |
|------|------|------|
| 单时相 | 1-3 月 | 变化检测基线 |
| 季节 | 3-6 月 | 物候差异 |
| 年度 | 全年 (median) | 年度分类 |
| 多年度 | 多年 median | 抗云/抗噪 |

### 决策点: Projection？

- 默认 `EPSG:4326` (GEE 默认)
- 面积/距离精确计算 → 用 UTM zone (`ee.Projection('EPSG:32650')` for Beijing)
- 不同 ROI 拼接 → 统一投影

## 3. Output Target (输出目标)

### 决策点: 输出什么？

| Target | 适用 | 成本/风险 |
|--------|------|----------|
| Map preview (geemap) | 探索/调试/演示 | 低 (本机) |
| Local GeoTIFF | <100 km² 区域 | 中 (`geemap.download_ee_image`) |
| Google Drive | 100-1000 km² | 中 (Drive 配额) |
| EE Asset | >1000 km² / 复用 | 高 (需 GCS bucket 或 CLI) |
| Tiled Asset | 任意大区域 | 高但稳健 |
| CSV/Table | 统计/时间序列 | 低 |
| Numeric/Stats | 内存中的计算 | 极低 |

### 决策点: 数据类型？

**多波段 Export 前必须统一 dtype**:

```python
# 危险: Float 索引 + Byte 掩膜混合
bad = ee.Image.cat([ndvi, water_mask])  # ndvi=Float, water_mask=Byte

# ✅ 修复: 统一 toFloat()
good = ee.Image.cat([ndvi.toFloat(), water_mask.toFloat()])
```

错误: `Exported bands must have compatible data types; found inconsistent types: Float32 and Byte`

### 决策点: 成本/规模风险？

| 指标 | 低 | 中 | 高 |
|------|------|------|------|
| 像素数 | <10M | 10M-100M | >100M |
| tile 数 | <10 | 10-100 | >100 |
| AOI 面积 | <1000 km² | 1k-10k km² | >10k km² |

**高风险必须**: ① 分块 Export ② dry-run 先 ③ 失败可重试单 tile

---

## 输出确认模板 (动笔前)

```
即将执行的 GEE 任务:

📍 Study Area:
   - Source: FAO GAUL level1
   - AOI: Beijing Shi (Beijing Shi, China)
   - Complexity: 中 (建议 simplify maxError=100)

📐 Analysis Scale:
   - Spatial: 10m (Sentinel-2 native)
   - Temporal: 2025-04-01 ~ 2025-10-31 (growing season)
   - Projection: EPSG:4326

💾 Output:
   - Target: EE Asset (projects/PROJECT_ID/assets/lcc)
   - Tiling: 50km coveringGrid (~30 tiles)
   - Dtype: Float32 (统一)

⚠️ 风险:
   - 像素数 ~1.6B (高)
   - tile 失败重试成本: 单 tile 15-30min

请确认或调整 → 确认后 dry-run → 确认后 --export
```

---

## 来源

- **官方**: https://developers.google.com/earth-engine/guides/guides
- **借鉴**: sadassimov/geemu-skill/references/research_design.md
- **实战**: 北京 16,000 km² 城市森林制图
