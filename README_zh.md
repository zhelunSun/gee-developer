# GEE Developer（中文版）

**Google Earth Engine (GEE) Python API 研究流程助手。动笔前约束方法论，执行时提供已验证工具。**

[![Version](https://img.shields.io/badge/version-3.5.0-blue.svg)](./SKILL.md)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](./LICENSE)
[![English](https://img.shields.io/badge/English-README-blue.svg)](./README.md)

---

## 它能做什么

GEE Developer 是一个三段式 GEE 技能，确保写出**科学上正确**的代码：

1. **动笔之前** — Research Design 三决策（研究区 / 分析尺度 / 输出目标）、环境自检、数据语义确认
2. **动笔之中** — 可导入工具（Task/Drive/Asset）、6 大错误决策树、8 条性能原则
3. **动笔之后** — 输出 RUN.md 和 DATA_LAYER.md，保证可复现

它解决 LLM 最常犯的错误：**代码能跑但科学上错**（例如 `Float` + `Byte` 混合波段类型、错误的云掩膜波段、缺失数据语义）。

---

## 与众不同

| 典型 GEE Skill | GEE Developer |
|---|---|
| 代码模板库 | **研究方法论约束器** + 工具 |
| 假设 Project ID 已设置 | **第一步：验证 Project ID + 环境** |
| 动笔前无检查 | **三段式决策门** |
| `task.start()` 立即执行 | **`--dry-run` 为默认**，`--export` 需显式触发 |
| 单一错误信息 | **6 大错误决策树** |
| "Exported bands must have compatible types" 难以调试 | **Export 前统一 dtype** |
| 无可复现性记录 | **RUN.md + DATA_LAYER.md 模板** |

---

## 何时使用

- "我需要做北京的土地覆被分类"
- "帮我搭一个城市森林制图的 GEE 工作流"
- "为什么我的 GEE 任务失败？"
- "如何把多波段影像导出到 Google Drive？"
- "帮我写 Python 下载某研究区的 Sentinel-2"

---

## 怎么用

```bash
# 1. 检查环境（必做的第一步）
python scripts/check_local_environment.py --project ee-your-project

# 2. 阅读 SKILL.md 了解三段式决策门
# 3. 按需阅读 references/：
#    - research-design.md（三决策详解）
#    - data-semantics.md（每个数据集的波段/单位/dtype）
#    - export-guardrails.md（dry-run + dtype 处理）
#    - land-cover-classification.md（完整分类模板）
#    - spatial-tiling.md（coveringGrid 大区域分块）
#    - urban-forest-workflow.md（城市森林制图特定）

# 4. 导入工具函数：
from references.utils import ee_init, task_summary, task_check, asset_exists
```

---

## 仓库结构

```
gee-developer/
├── SKILL.md                              282 行（主入口）
├── scripts/
│   └── check_local_environment.py        187 行（环境自检）
├── references/
│   ├── utils.py                          189 行（Task/Asset/Drive 工具）
│   ├── research-design.md                139 行（三决策门）
│   ├── data-semantics.md                 110 行（数据集速查）
│   ├── export-guardrails.md              211 行（Export 安全）
│   ├── land-cover-classification.md      185 行（完整分类模板）
│   ├── spatial-tiling.md                 127 行（coveringGrid 分块）
│   ├── urban-forest-workflow.md          114 行（域特定）
│   └── templates/
│       ├── RUN.md                         78 行（运行记录）
│       └── DATA_LAYER.md                  77 行（数据决策）
├── CHANGELOG.md
├── README.md
├── README_zh.md                          （本文件）
├── LICENSE                               （MIT）
└── .gitignore
```

---

## 设计灵感

本技能是两份参考技能的综合：

- **[Zhihong-KE/gee-python-skill](https://github.com/Zhihong-KE/gee-python-skill)**：贡献了 `utils.py` 可导入模式 + Task/Drive/Asset 工具链（510 行，极简）
- **[sadassimov/geemu-skill](https://github.com/sadassimov/geemu-skill)**：贡献了三决策门、环境自检、Export dry-run 守卫、RUN.md/DATA_LAYER.md 可复现性模板

本技能的独特贡献是**融合**：工具（Zhihong）+ 方法论（GEEMu）+ 来自 16,000 km² 北京城市森林制图实战的经验。

---

## 适用场景

- 城市森林格局与结构制图
- 土地覆被分类与变化检测
- 生态环境遥感监测
- 时序影像分析
- 任何需要"科学上正确"的 GEE 工作流

---

## 协议

MIT — 详见 [LICENSE](./LICENSE)。

---

## 贡献

欢迎在项目仓库提 Issue 和 PR。
