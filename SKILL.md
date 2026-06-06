---
name: GEE Developer
description: Google Earth Engine (GEE) Python API 研究流程助手。覆盖环境自检、网络代理、Research Design 3 决策、AOI 策略、数据语义、代码生成、Export 守卫。用于遥感制图、土地覆被分类、变化检测、城市森林分析等场景。
triggers:
  - "GEE"
  - "Google Earth Engine"
  - "earthengine"
  - "ee.Initialize"
  - "geemap"
  - "Sentinel-2 classification"
  - "ee.Classifier"
  - "Export.image"
  - "coveringGrid"
  - "Dynamic World"
  - "ESRI LULC"
  - "FROM-GLC10"
  - "样本迁移"
  - "弱标签"
  - "土地覆被"
  - "land cover"
  - "城市森林"
  - "urban forest"
  - "urbfo"
  - "土地分类"
  - "分类"
  - "遥感"
  - "remote sensing"
  - "gee超时"
  - "gee性能优化"
  - "gee抓取"
  - "Sentinel"
  - "NDVI"
  - "Copernicus"
  - "LANDSAT"
  - "research design"
  - "AOI"
agent_created: true
version: 3.5.0
---

# GEE Developer Skill — Python API 研究流程助手

> **v3.5 重构**: 借鉴两个竞品的设计哲学——`Zhihong-KE/gee-python-skill` 的极简可执行工具 + `sadassimov/geemu-skill` 的"研究流程纪律"。本 skill 角色升级: 不只是"代码模板库",更是"研究方法论约束器"。
>
> **核心设计**: 先做"研究设计三决策"(区域/尺度/输出),再做"环境自检",最后才写代码。三段式不可压缩。

---

## 0. 黄金法则（先看这个）

| 阶段 | 第一原则 |
|------|---------|
| 任务开始 | **Project ID 第一** — 没有 PROJECT_ID 不可调用 `ee.Initialize()` |
| 数据语义 | **先解释波段含义**,再做缩放/掩膜/阈值 — LLM 最常错的"语法对但科学错" |
| AOI 决策 | **复杂度 → 策略** — 简单/复杂/超大/用户上传矢量 4 路径 |
| Export | **dry-run 先** — 任何写数据的 task 必须有 `--dry-run` 默认 |
| Export 数据类型 | **多波段必须统一 dtype** — Float 索引 + Byte 掩膜混合会失败 |
| 错误调试 | 报错信息 → §3 错误表 → §4 性能原则 → 决策树 |

---

## 1. 必做：环境自检 (5 秒完成)

```bash
python scripts/check_local_environment.py --project <PROJECT_ID>
```

| 检查项 | 通过条件 |
|--------|---------|
| `ee` 安装 | ✅ importable |
| `geemap` 安装 | ✅ importable |
| Earth Engine credentials | ✅ `~/.config/earthengine/credentials` 存在 |
| Project ID | ✅ `--project` 或 `EE_PROJECT` env 已设置 |
| `ee_initialize()` 成功 | ✅ 在线连接 OK |

**若失败诊断顺序**:
1. **网络受限** → 检查 `HTTP_PROXY` / `HTTPS_PROXY` (最常见原因)
2. **缺凭证** → `earthengine authenticate`
3. **其他** → 查 `references/local_environment.md`

---

## 2. Research Design 三决策（动笔之前）

每个 GEE 任务必须先回答这 3 个问题:

### 2.1 Study Area (研究区)

| 类型 | 推荐源 | 风险点 |
|------|--------|--------|
| 行政边界 | `FAO/GAUL/2015/level0\|1\|2` | ⚠️ GADM **不是** GEE public asset |
| 用户上传矢量 | `geemap.shp_to_ee` / `geojson_to_ee` / `gdf_to_ee` | CRS/几何类型/feature 数 |
| Bbox | `ee.Geometry.Rectangle([w, s, e, n])` | 仅近似 |
| 几何点/线 | `ee.Geometry.Point/LineString` | 需 buffer 转 polygon |
| 已生成网格 | `ee.FeatureCollection("your/grid/asset")` | 复用 |

**复杂度 → 策略**:
- **简单** (单边界) → 直接 filter
- **复杂** (多边界/有洞) → `simplify(maxError=100)` + `buffer(100)`
- **超大** (>10k km²) → bbox-first filter, exact ROI for final stats
- **边界未确定** → 给 2-3 选项让用户确认

### 2.2 Analysis Scale (分析尺度)

| 决策 | 选项 | 影响 |
|------|------|------|
| Spatial scale | 数据集 native / 测试更粗 | 像素数 = (AOI/scale)² |
| Temporal window | 季节/全年/多时相 | 决定 composite 方式 |
| Projection | EPSG:4326 (默认) / UTM | 影响面积计算 |
| Data type | Float32 / Byte / Int16 | Export 必须统一 |

**原则**: scale = max(数据 native 精度, 你的科学需求精度)

### 2.3 Output Target (输出目标)

| Target | 适用场景 | 成本 |
|--------|---------|------|
| Map preview (geemap) | 探索/调试 | 低 (本机内存) |
| GeoTIFF local download | 中小区域 (<100 km²) | 中 (geemap.download_ee_image) |
| Drive export | 中大区域 (100-1000 km²) | 中 (Drive 配额) |
| Asset export | 超大区域 / 复用 | 高 (需 GCS bucket 或 CLI) |
| Tiled export (coveringGrid) | 任意大区域 | 高但稳健 (失败可重试单 tile) |
| CSV/Table | 统计/时间序列 | 低 (Export.table) |

**输出确认清单** (动笔前向用户确认):
- [ ] Output target (Drive/Asset/local)
- [ ] Scale (计算 + 导出)
- [ ] AOI + 时间窗
- [ ] 数据集 + 关键变换
- [ ] 成本/规模风险 (像素数, tile 数)

---

## 3. 6 大错误速查（决策树表）

| 错误 | 根因 | 修复优先级 |
|------|------|----------|
| `Computation timed out` | 5min 超时 / 大区域 | ① 增 scale ② 增 tileScale ③ 少波段 ④ 改 sample() ⑤ 切批量 |
| `User memory limit exceeded` | 对象数据太大 | ① `geometries=False` ② 少波段 ③ Export 替 getInfo |
| `Too many concurrent aggregations` | map() 中 reduceRegion | 改 `reduce()` + `aggregate_*()` |
| `Too many pixels` | 像素数超限 | `maxPixels=1e9/1e13` + `bestEffort=True` |
| `Internal Error` | 复杂度过高 | ① 拆 expression ② 删 .clip() ③ 重试 |
| `Exported bands must have compatible data types` | Float 索引 + Byte 掩膜混合 | **export 前 `.toFloat()` 统一所有波段** |
| `Asset not found` | assetId 拼写 | `projects/{project}/assets/{path}` 格式 + 5min 同步 |
| `Quota exceeded` | 配额用尽 | 等待 24h 或升级 project |

**调试黄金法则**:
1. **小区域先行** — 任何全区域操作前先 1000 km² 验证
2. **dry-run 先** — 任何 Export 任务用 `--dry-run` 验证
3. **看 Task 页面** — `code.earthengine.google.com/tasks`
4. **重置连接** — `ee.Reset() + ee.Initialize()` 解决 50% 莫名错误

---

## 4. 性能优化 8 原则

| # | 原则 | 数值参考 |
|---|------|---------|
| 1 | `scale` 第一道防线 | 采样 30m / 统计 100m / 导出 10m |
| 2 | `tileScale` 内存管理 | > 5000 km² 从 16 起 |
| 3 | `maxPixels` 上限 | 区域 1e9 / 导出 1e13 |
| 4 | `getInfo()` 最小化 | 200-500ms/次, 循环禁用 |
| 5 | `region=` 替代 `.clip()` | **永远** |
| 6 | `geometries=False` | 训练/验证 |
| 7 | 波段选择 | 6 核心波段, 23→6 减 67% 内存 |
| 8 | sample() > stratifiedSample() > sampleRegions() | 大区域首选 sample() |

---

## 5. Export 守卫（必看）

```python
# 1. 多波段统一 dtype
image_to_export = image.toFloat()  # 一致类型

# 2. dry-run 默认
def export_image(image, region, scale, dry_run=True):
    params = {"image": image, "region": region, "scale": scale, "maxPixels": 1e13}
    if dry_run:
        print(f"[DRY-RUN] Would export with: {params}")
        return
    task = ee.batch.Export.image.toDrive(**params)
    task.start()

# 3. 大区域必须分块
def export_with_tiling(image, aoi, tile_size_m=50000, dry_run=True):
    grid = aoi.coveringGrid("EPSG:4326", tile_size_m)
    n = grid.size().getInfo()
    print(f"[DRY-RUN] Would export {n} tiles to Asset")
    if dry_run:
        return
    for i in range(n):
        geom = ee.Feature(grid.toList(n).get(i)).geometry()
        task = ee.batch.Export.image.toAsset(
            image=image, description=f"tile_{i:04d}",
            assetId=f"projects/PROJECT_ID/assets/tile_{i:04d}",
            region=geom, scale=10, maxPixels=1e13
        )
        task.start()
```

**关键规则**:
- Export 前必须确认 output target、scale、region
- 多波段必须 `toFloat()` 统一 dtype
- 永远先 `--dry-run`,后 `--export`
- 失败后用 `references/utils.py` 的 `task_summary()` / `task_cancel()`

---

## 6. 数据语义（动笔之前）

**每个数据集必须先确认 5 项**:

| 字段 | Sentinel-2 SR | Dynamic World | FROM-GLC10 |
|------|---------------|---------------|------------|
| Scale | 10m (Band 2/3/4/8) | 10m | 10m |
| Unit | 反射率 (0-10000) | Class (0-8) | Class (10-100) |
| dtype | Int16 | Int8 | Byte |
| 缩放 | `÷10000` (TOA) | 无 | 无 |
| QA/Mask | `QA60` bitmask + `SCL` | 9 类自带 | 无 (直接用) |

**绝对禁止**: 不查表就套 `img / 10000` 或 `img / 100` — 不同数据集缩放因子不同。

---

## 7. Quick Reference

| 操作 | 代码 |
|------|------|
| 初始化 | `ee.Initialize(project='...')` |
| 提交任务 | `task.start(); print(task.id)` |
| 任务列表 | `ee.batch.Task.list()` |
| 取消任务 | `t.cancel()` |
| Asset 存在 | `ee.data.getAsset(id)` |
| 内存修复 | `reduceRegion(..., tileScale=4)` |
| Drive 连接 | `build('drive', 'v3', credentials=creds)` |
| 加载本地矢量 | `geemap.shp_to_ee('path.shp')` |

---

## 8. 输出物（可复现性）

每次 GEE 任务输出到 `runs/YYYYMMDD-HHMM-task-name/`:

```
runs/
  code.py              # 完整可运行代码
  RUN.md               # 运行记录
  DATA_LAYER.md        # 数据集决策（为什么选这个？为什么这个缩放？）
  sources.md           # 引用源
```

模板见 `references/templates/`。

---

## 9. 资源

- [GEE Python API](https://developers.google.com/earth-engine/guides/python_install)
- [geemap 文档](https://geemap.org/)
- [Awesome GEE Datasets](https://github.com/giswqs/awesome-gee-community-datasets)

**内部 references** (按需加载):
- `scripts/check_local_environment.py` — 环境自检
- `references/utils.py` — Task/Asset/Drive 工具
- `references/research-design.md` — 3 决策详解
- `references/data-semantics.md` — 数据语义表
- `references/boundary-strategy.md` — AOI 复杂度策略
- `references/export-guardrails.md` — Export 守卫
- `references/templates/` — RUN.md / DATA_LAYER.md 模板
- `references/land-cover-classification.md` — 完整分类模板
- `references/spatial-tiling.md` — coveringGrid 分块
- `references/urban-forest-workflow.md` — 域特定(城市森林)

---

## Changelog

- **3.5.0** (2026-06-06): 借鉴两个竞品重构 — 加入 Research Design 三决策、环境自检脚本、Export 守卫、数据语义检查、输出物模板。**新增 scripts/check_local_environment.py**。定位升级: 从"代码模板库"到"研究方法论约束器"。
- **3.0.0** (2026-06-06): 主文档精简到 226 行, 工作流/工具移到 references/
- **2.0.0** (2026-06-06): §0 黄金法则 + §8 城市森林 + §9 常见陷阱 + §10 Debug 决策树
- **1.0.0** (2026-06-05): 初始版本
