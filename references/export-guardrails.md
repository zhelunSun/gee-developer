# Export 守卫 (Guardrails)

> v3.5 引用文档 — 配合主 SKILL.md §5 使用
> 借鉴: sadassimov/geemu-skill (强约束的 Export 流程)

## 核心原则

**任何写数据/启动 batch 任务的代码必须**:
1. 有 `--dry-run` 模式
2. 列出所有参数 (image, region, scale, crs, maxPixels, target)
3. **不自动 start()** task
4. 用户显式 `--export` 才执行

## 标准 Export 模板

```python
import argparse
import ee

ee.Initialize(project="PROJECT_ID")


def export_image_to_drive(
    image: ee.Image,
    region: ee.Geometry,
    description: str,
    folder: str = "GEE_Exports",
    scale: int = 10,
    crs: str = "EPSG:4326",
    max_pixels: float = 1e13,
    dry_run: bool = True,
):
    """带 dry-run 守卫的 Drive 导出"""
    params = {
        "image": image.toFloat(),  # 关键: 统一 dtype
        "description": description,
        "folder": folder,
        "fileNamePrefix": description,
        "region": region,
        "scale": scale,
        "crs": crs,
        "maxPixels": max_pixels,
    }
    if dry_run:
        print(f"[DRY-RUN] Would export to Drive:")
        for k, v in params.items():
            if k == "image":
                print(f"  {k}: <Image: {v.bandNames().getInfo()}>")
            else:
                print(f"  {k}: {v}")
        return None
    task = ee.batch.Export.image.toDrive(**params)
    task.start()
    print(f"[EXPORT] Started: {task.id}")
    return task


def export_image_to_asset(
    image: ee.Image,
    region: ee.Geometry,
    description: str,
    asset_id: str,
    scale: int = 10,
    dry_run: bool = True,
):
    """带 dry-run 守卫的 Asset 导出"""
    params = {
        "image": image.toFloat(),
        "description": description,
        "assetId": asset_id,
        "region": region,
        "scale": scale,
        "maxPixels": 1e13,
    }
    if dry_run:
        print(f"[DRY-RUN] Would export to Asset:")
        for k, v in params.items():
            if k == "image":
                print(f"  {k}: <Image: {v.bandNames().getInfo()}>")
            else:
                print(f"  {k}: {v}")
        return None
    task = ee.batch.Export.image.toAsset(**params)
    task.start()
    return task


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", default=True)
    parser.add_argument("--export", action="store_true", help="Actually start the task")
    args = parser.parse_args()

    dry_run = not args.export  # 默认 dry-run, --export 才执行

    # 准备 image (示例: 加载 S2 median)
    s2 = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED") \
        .filterDate("2025-04-01", "2025-10-31") \
        .filterBounds(ee.Geometry.Point([116.4, 39.9])) \
        .first()
    aoi = ee.Geometry.Rectangle([116.0, 39.5, 116.8, 40.0])

    export_image_to_drive(s2, aoi, "beijing_s2_test", dry_run=dry_run)
```

## 多波段 dtype 统一 (必看)

### 危险模式

```python
# ❌ Float 索引 + Byte 掩膜混合
ndvi = s2.normalizedDifference(["B8", "B4"]).rename("NDVI")  # Float32
water = ndvi.gt(0.2).selfMask().toByte().rename("water")     # Byte
bad = ndvi.addBands(water)
ee.batch.Export.image.toDrive(image=bad, ...)  # 💥 失败
```

### 修复方案

```python
# ✅ 方案 1: 全部 toFloat (适合后续计算)
good = ndvi.addBands(water.toFloat())

# ✅ 方案 2: 分类图分开导出 (保持 Byte 节省空间)
ndvi_task = ee.batch.Export.image.toDrive(image=ndvi, ...)
water_task = ee.batch.Export.image.toDrive(image=water, ...)

# ✅ 方案 3: updateMask 替代 addBands (不增加波段)
masked_ndvi = ndvi.updateMask(water)
masked_task = ee.batch.Export.image.toDrive(image=masked_ndvi, ...)
```

## 错误: Exported bands must have compatible data types

**触发条件**: 任何 Float + Byte/Int16 混合的 addBands

**诊断**:
```python
# 检查每个波段的 dtype
for band in image.bandNames().getInfo():
    dtype = image.select(band).getInfo()["bands"][0]["data_type"]
    print(f"{band}: {dtype}")
```

**修复**: Export 前 `.toFloat()` 或分 task 导出。

## 覆盖导出 (Asset)

默认 Asset 不可覆盖,需要:

```python
task = ee.batch.Export.image.toAsset(
    image=image,
    description="tile_0042",
    assetId="projects/PROJECT_ID/assets/lcc/tile_0042",
    region=region,
    scale=10,
    maxPixels=1e13
)
# 设置 allowOverwrite (在 ee.batch.Export.image.toAsset 内部使用)
# 注意: 不同 API 版本参数名可能不同
```

或先删除再上传:
```python
def safe_overwrite_asset(asset_id: str):
    try:
        ee.data.deleteAsset(asset_id)
        print(f"Deleted existing: {asset_id}")
    except ee.ee_exception.EEException:
        pass  # 资产不存在
```

## 大区域分块 (coveringGrid)

参考 `references/spatial-tiling.md`。要点:
- 每块独立 Export → 失败可重试
- 最后 `mosaic()` 拼接
- 网格大小: 50km (北京 ~30 块) / 100km (省 ~10 块)

## Task 监控 (用 utils.py)

```python
from references.utils import task_summary, task_check, task_cancel

# 启动后监控
task_summary()  # 所有任务状态
task_check("beijing")  # 关键字过滤
task_cancel("FAILED")  # 取消 FAILED 状态

# 批量处理
from references.utils import batch_submit
configs = [
    {"task": task1, "desc": "tile_0000"},
    {"task": task2, "desc": "tile_0001"},
    ...
]
batch_submit(configs, rate_limit=0.5)  # 每 0.5s 提交一个
```

## 检查清单 (Export 前)

- [ ] Project ID 已确认
- [ ] Output target 已确认 (Drive/Asset/local)
- [ ] Region 已定义且 simplify
- [ ] Scale 与数据集 native 匹配
- [ ] dtype 统一 (多波段 → `.toFloat()`)
- [ ] maxPixels 设置 (1e13)
- [ ] dry-run 已验证参数
- [ ] 分块 (AOI > 1000 km²)
- [ ] 失败恢复方案 (单 tile 重试)
