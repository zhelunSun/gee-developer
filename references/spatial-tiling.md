# 空间分块模板 (coveringGrid)

> v3.0 引用文档 — 配合主 SKILL.md §3 使用

## 为什么需要分块？

全区域 Export 一次性任务会：
- 任务过大导致内部失败
- 重试成本高（从头开始）
- 阻塞其他任务

**分块策略**: 用 `coveringGrid` 把 AOI 切成小块，每块独立 Export，失败可重试单个 tile。

## 标准模板

```python
import ee
ee.Initialize()

# 1. 定义 AOI
aoi = ee.FeatureCollection("FAO/GAUL/2015/level1") \
    .filter(ee.Filter.eq("ADM0_CODE", 147295)) \
    .filter(ee.Filter.eq("ADM1_NAME", "Beijing Shi")) \
    .geometry()

# 2. 生成网格
# 50km ≈ 0.5°；100km ≈ 1°；越小越稳健
GRID_SIZE_M = 50000
grid = aoi.coveringGrid("EPSG:4326", GRID_SIZE_M)
grid_list = grid.toList(grid.size())

# 3. 计算总块数
n_tiles = grid.size().getInfo()
print(f"Total tiles: {n_tiles}")

# 4. 逐块 Export (可并行)
for i in range(n_tiles):
    geom = ee.Feature(grid_list.get(i)).geometry()

    # ... S2 composite, classification 等操作 ...

    task = ee.batch.Export.image.toAsset(
        image=classification,
        description=f"lcc_tile_{i:04d}",
        assetId=f"projects/ee-your-project/assets/lcc/tile_{i:04d}",
        region=geom,
        scale=10,
        maxPixels=1e13
    )
    task.start()
    print(f"Tile {i}: {task.id}")

# 5. 拼接
collection = ee.ImageCollection("projects/ee-your-project/assets/lcc/*")
mosaic = collection.mosaic()
# 注意: 用 mosaic() 而非 median()，因为 tile 间无 overlap
```

## 网格大小选择

| 网格 | 块数 (北京 16k km²) | 单块任务时长 | 失败重试成本 |
|------|---------------------|--------------|--------------|
| 25 km | ~120 | 5-10 min | 单块 5 min |
| 50 km | ~30 | 15-30 min | 单块 30 min |
| 100 km | ~8 | 1-2 h | 单块 1-2 h |
| 200 km | ~2 | 4-8 h | 全部重做 |

**推荐**: 50 km (平衡粒度与稳健性)

## 失败处理

```python
# 检查任务状态
from references.utils import task_summary, task_cancel

task_summary()  # 查看所有任务状态

# 取消失败任务的描述
task_cancel("FAILED")  # 取消所有 FAILED 状态的任务

# 找到失败的 tile 重新提交
failed_tiles = task_check("lcc_tile_")  # 找到 FAILED 的 tile
for t in failed_tiles:
    # 重新构建任务...
    pass
```

## 拼接 (Mosaic)

```python
# 1. 简单 mosaic (无 overlap)
collection = ee.ImageCollection("projects/your-project/assets/lcc/*")
result = collection.mosaic()

# 2. 带 overlap 拼接 (重叠区取第一有效值)
# mosaic() 已经是默认行为

# 3. 导出拼接结果
task = ee.batch.Export.image.toAsset(
    image=result,
    description="lcc_mosaic",
    assetId="projects/your-project/assets/lcc_mosaic",
    region=aoi, scale=10, maxPixels=1e13
)
task.start()
```

## 替代方案：分块 mosaic 直接合成

```python
# 在 server 端 mosaic 后再导出一次（避免本地镶嵌）
def classify_tile(geom):
    # ... 分类逻辑
    return classification

grid = aoi.coveringGrid("EPSG:4326", 50000)
classified = grid.map(lambda f: ee.Feature(f).set("class", classify_tile(ee.Feature(f).geometry())))
# 然后导出 classified
```

## 最佳实践

1. **先 Pilot 验证**: 单 tile 跑通后再批量
2. **保留 tile 独立**: 失败可重试，不要一次 mosaic 后导出
3. **分块 ID 命名规范**: `lcc_tile_{i:04d}` 便于排序和筛选
4. **监控 Task 页面**: `code.earthengine.google.com/tasks`
5. **夜间提交批量任务**: 配额恢复快
