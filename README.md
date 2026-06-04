# Industry Research Skill

> **从行业关键词到专业报告，10 分钟生成一份带图表、带数据溯源、带多格式交付的完整行业研究。**

一句话触发，Agent 自动完成：模式识别 → 关键词扩充 → 数据采集 → 图表生成 → 咨询级叙事撰写 → DOCX/PDF 交付 → 质量验收。覆盖速查简报、完整行业分析、市场洞察、一级市场研究和竞品分析五大场景。

---

## 核心定位

基于 AI Agent 的专业行业研究技能。内置 **5 种分析模式 + 5 大分析框架（PEST / BCG / SWOT / 波特五力 / 咨询洞察）+ 9 种图表类型 + 15 个引用文件 + 9 个增强脚本**，输出可直接交付的多格式研究报告。

| 维度 | 本 Skill 提供的能力 |
|:-----|:-------------------|
| **模式识别** | `mode_router.py` 自动识别 5 种模式 + 缺失参数主动确认，不静默假设默认值 |
| **数据采集** | 10 维度关键词扩充 + 搜索自动分类 + 官方/企业/协会/研究机构 7 级数据源优先级 |
| **图表生成** | 9 种 matplotlib 图表（柱线/环形/堆叠/瀑布/多面板/标注折线/水平条/雷达/散点），200dpi 红色视觉 |
| **叙事风格** | 咨询级叙事：论断→证据→解读→启示，断言式图表标题，禁止标签式板块和项目符号列表 |
| **数据校验** | DataValidator 三层校验（通过/警告/错误）+ SourceTracker 来源可信度评级 |
| **多格式交付** | Markdown → DOCX（python-docx 物理嵌入图片）→ PDF（Word COM 或 weasyprint 三级降级） |

---

## 架构与技术栈

```
用户输入行业关键词 + 需求描述
            │
            ▼
    ┌─────────────────┐
    │   SKILL.md      │  ← Agent 入口：5 种模式路由、9 步工作流、视觉规范
    │   (技能定义)     │
    └────────┬────────┘
             │
    ┌────────▼────────┐
    │ Step 1-2: Plan  │  ← mode_router.py 识别模式 + 输出格式
    │   & Scope       │     keyword_expander.py 扩展 10 维度搜索词
    └────────┬────────┘
             │
    ┌────────▼────────┐
    │ Step 3: Load    │  ← 按模式按需加载引用文件：
    │   References    │     框架契约 → 分析方法 → 结构/风格/图表/输出规范
    └────────┬────────┘
             │
    ┌────────▼────────┐
    │ Step 4: Collect │  ← WebSearch + 7 级数据源优先级
    │   & Organize    │     search_organizer.py 自动分类
    │                 │     data_extractor.py 提取 + 校验 + 溯源
    └────────┬────────┘
             │
    ┌────────▼────────┐
    │ Step 5-6: Build │  ← 结构化大纲 + chart_generator.py 渲染 PNG
    │  &  Chart       │     9 种图表 / 200dpi / 断言式标题 / #C00000 红色
    └────────┬────────┘
             │
    ┌────────▼────────┐
    │ Step 7: Write   │  ← 咨询风格叙事写作：论断→证据→解读→启示
    │   Narrative     │    禁止标签块，图表 = 论据，每 2 页至少 1 张图
    └────────┬────────┘
             │
    ┌────────▼────────┐
    │ Step 8: Convert │  ← Markdown 源文件
    │   &  Deliver    │     → report_converter.py → DOCX（图片物理嵌入）
    │                 │     → docx_to_pdf.py → PDF（Word COM，备选 weasyprint）
    └────────┬────────┘
             │
    ┌────────▼────────┐
    │ Step 9: Verify  │  ← quality_checklist.md 11 项验收
    │   &  Validate   │     report_validator.py 4 项自动验证
    └────────┬────────┘
```

### 系统架构流程图

```mermaid
flowchart TB
    User(["用户输入行业关键词 / 需求描述"]) --> Mode

    subgraph Mode["模式识别与规划"]
        direction TB
        M1["mode_router.py<br/>自动识别 5 种模式"]
        M2["缺失参数主动确认<br/>mode / format / audience"]
        M3["keyword_expander.py<br/>10 维度搜索词扩充"]
        M1 --> M2 --> M3
    end

    Mode --> Load

    subgraph Load["按需加载引用文件"]
        direction TB
        L1["framework_contract.md<br/>分析框架 + 证据规则"]
        L2["分析方法库（按模式选择）<br/>市场测算 / 品类增长 / 渠道 / 消费 / 竞争 / 洞察"]
        L3["structure / style / chart / output 规范"]
        L1 --> L2 --> L3
    end

    Load --> Data

    subgraph Data["数据采集与整理"]
        direction TB
        D1["WebSearch<br/>7 级数据源优先级"]
        D2["search_organizer.py<br/>自动分类到 10 维度"]
        D3["data_extractor.py<br/>提取 + DataValidator + SourceTracker"]
        D1 --> D2 --> D3
    end

    Data --> Chart

    subgraph Chart["图表资产生成"]
        direction TB
        C1["chart_generator.py<br/>9 种图表类型"]
        C2["200dpi / 断言式标题<br/>#C00000 红色视觉体系"]
        C1 --> C2 --> C3["图表资产池<br/>3-19 张 PNG"]
    end

    Chart --> Write

    subgraph Write["咨询叙事撰写"]
        direction TB
        W1["论断 → 证据 → 解读 → 启示<br/>咨询风格叙事流程"]
        W2["图表即论据<br/>每 2 页至少 1 张图"]
        W1 --> W3["Markdown 源文件<br/>含完整 ![[caption]](chart.png) 引用"]
    end

    Write --> Convert

    subgraph Convert["多格式交付"]
        direction LR
        CV1["report_converter.py<br/>MD → DOCX（图片物理嵌入）"]
        CV2["docx_to_pdf.py<br/>DOCX → PDF（Word COM）"]
        CV3["md_to_pdf.py<br/>MD → PDF（weasyprint 备选）"]
        CV1 --> CV2
        CV1 --> CV3
    end

    Convert --> Verify

    subgraph Verify["质量验收"]
        direction TB
        V1["quality_checklist.md<br/>11 项人工验收"]
        V2["report_validator.py<br/>4 项自动验证"]
        V1 --> V2
    end

    Verify --> Output

    subgraph Output["最终交付物"]
        direction LR
        O1["DOCX 报告<br/>物理嵌入图表"]
        O2["PDF 报告<br/>打印级排版"]
        O3["Markdown 源文件<br/>可编辑可复用"]
        O4["PNG 图表资产<br/>200dpi 高质量"]
    end

    style Mode fill:#fef3e2,stroke:#F5A623,stroke-width:2px
    style Load fill:#f3e5f5,stroke:#9C27B0,stroke-width:2px
    style Data fill:#e8f4fd,stroke:#4A90D9,stroke-width:2px
    style Chart fill:#ffe0e0,stroke:#C00000,stroke-width:2px
    style Write fill:#e8f5e9,stroke:#4CAF50,stroke-width:2px
    style Convert fill:#fff3e0,stroke:#FF9800,stroke-width:2px
    style Verify fill:#e0f7fa,stroke:#00BCD4,stroke-width:2px
    style Output fill:#fce4ec,stroke:#E91E63,stroke-width:2px
```

### 技术栈矩阵

| 层级 | 组件 | 技术 | 作用 |
|:-----|:-----|:-----|:-----|
| **规范层** | 框架契约 | `framework_contract.md` | 5 种模式的分析框架定义 + 7 级数据源优先级 |
| | 结构契约 | `structure_contract.md` | 各模式的报告章节架构（页数预算、章节顺序） |
| | 风格契约 | `style_contract.md` | 统一红色视觉体系 `#C00000`、断言式图表标题 |
| | 图表规范 | `chart_creation_guide.md` | 9 种图表类型完整数据格式、密度规则、标题规范 |
| | 叙事示例 | `narrative_examples.md` | 咨询叙事正反对比、段落结构、过渡句式模板 |
| | 输出规范 | `output_specs.md` | PDF/DOCX/PPTX 交付格式要求 |
| **分析方法层** | 市场测算 | `market_sizing.md` | TAM/SAM/SOM、自上而下+自下而上交叉验证 |
| | 品类增长 | `category_growth.md` | 量价分解、生命周期定位、品类四象限 |
| | 渠道分析 | `channel_analysis.md` | 渠道份额追踪、迁移矩阵、效率对标 |
| | 消费者行为 | `consumer_behavior.md` | 三维分群、需求矩阵、购买旅程 |
| | 竞争分析 | `competitive_analysis.md` | CR3/CR5/HHI、6 维雷达图、份额归因桥接 |
| | PE/VC 研究 | `pevc_research.md` | 投资论点、融资框架、退出路径、估值逻辑 |
| | 洞察方法论 | `insight_methodology.md` | 5 步洞察流程、So What 检验、7 种对比类型 |
| **脚本层** | 模式路由 | `mode_router.py` (纯 Python) | 关键词匹配自动识别，缺失时主动询问 |
| | 关键词扩充 | `keyword_expander.py` (纯 Python) | 10 维度 × 3-4 搜索词/维度 |
| | 图表生成 | `chart_generator.py` (matplotlib + numpy) | 9 种图表 / 200dpi / 红色视觉 / 中文兼容 |
| | 数据提取 | `data_extractor.py` (纯 Python + regex) | 9 种关键数据点 + 校验 + 溯源 |
| | 搜索整理 | `search_organizer.py` (纯 Python) | 自动分类到 10 维度 / 导出结构化 JSON |
| | 融资格式化 | `funding_formatter.py` (纯 Python) | CSV/JSON → 标准化 Markdown 融资表格 |
| | MD→DOCX | `report_converter.py` (python-docx) | 图片物理嵌入 / CJK 字体 / 图片缺失降级占位符 |
| | DOCX→PDF | `docx_to_pdf.py` (pywin32 + Word COM) | Windows 原生 PDF 转换，保留排版一致性 |
| | MD→PDF | `md_to_pdf.py` (weasyprint + GTK) | 非 Windows 环境备选方案 |
| | 报告验证 | `report_validator.py` (纯 Python) | 图片存在性 / DOCX 嵌入 / 图表密度 / 未引用检测 |
| **数据层** | 图表资产 | PNG (200dpi, RGB) | 红色视觉：#C00000 主色，8 色轮换 |
| | 报告文档 | DOCX (python-docx) | 物理嵌入图片，CJK 字体，可编辑表格 |
| | 源文件 | Markdown (.md) | 可版本控制、可复用、可二次编辑 |

### 依赖环境

```bash
# 核心依赖
pip install python-docx matplotlib numpy

# 可选依赖
pip install pywin32          # DOCX→PDF 转换（仅 Windows）
pip install weasyprint       # MD→PDF 备选方案（需 GTK3 运行时）
```
> **推荐**：若已安装 Pandoc，MD→DOCX 转换更稳定：`pandoc input.md -o output.docx --resource-path=.`

---

## Before / After 对比

| 维度 | ❌ 传统方式 | ✅ 本 Skill |
|:-----|:-----------|:-----------|
| **分析框架** | 凭经验拼凑，框架缺失或顺序混乱 | 5 种模式各有明确定义的框架契约、结构契约和分析方法 |
| **数据来源** | 随手搜索，未分级，来源不清 | 7 级数据源优先级 + SourceTracker 可信度评级 + 来源标注 |
| **图表质量** | 截图粘贴，分辨率低，标题仅描述类型 | 200dpi matplotlib 渲染，断言式标题，9 种图表类型规范 |
| **叙事质量** | 标签式堆砌，项目符号列表，无证据链 | 论断→证据→解读→启示咨询叙事弧，narrative_examples.md 正反对比 |
| **格式转换** | 手动排版 PDF，图表丢失、字体乱码 | 图片物理嵌入 DOCX → Word COM 转 PDF，三级降级策略 |
| **质量检查** | 交付后才发现图表缺失、数据未溯源 | quality_checklist.md 11 项验收 + report_validator.py 4 项自动验证 |
| **模式选择** | 用户需自己判断报告类型 | mode_router.py 自动识别，缺失参数主动提问确认 |
| **效率** | 一份深度报告 2-5 天（含搜索、整理、写作、排版） | 15 分钟完成全流程 |

---

## 五种分析模式

| 模式 | 用途 | 输出规模 | 核心分析框架 |
|:-----|:-----|:-----|:-----|
| **速查模式** | 快速了解、会前准备、一分钟背调 | 1-3 页简报 | 行业定义、核心数据、头部玩家、3 机遇 + 3 风险 |
| **完整行业分析** | 全面行业报告，向高层汇报 | 15-35 页报告 | PEST + 价值链 + 市场规模 + 波特五力 + SWOT |
| **市场洞察报告** | 咨询风格市场机会洞察 | 精炼洞察报告 | 市场交叉验证 + 增长分解 + 渠道迁移 + 消费者分群 |
| **一级市场研究** | PE/VC 投资备忘录、融资分析 | 投资研究报告 | 投资论点 + 融资框架 + 退出路径 + 估值逻辑 |
| **竞品分析** | 竞争对手对比、能力评分、SWOT | 竞品矩阵报告 | CR3/HHI + 6 维雷达 + 份额归因 + SWOT 对比 |

---

## 快速上手

### 安装

```bash
# 克隆仓库到本地
git clone https://github.com/Guan-Yep/industry-research.git
cd industry-research

# 安装核心依赖
pip install python-docx matplotlib numpy

# 可选依赖（PDF 转换）
pip install pywin32          # Windows 下 DOCX→PDF 推荐
```

### 9 步工作流

| 步骤 | 名称 | 核心任务 | 产出 |
|:-----|:-----|:---------|:-----|
| **Step 1** | 确认参数 | 模式和输出格式缺失时主动询问用户 | 需求锁定 |
| **Step 2** | 定义范围 | 确定研究范围、数据要求、地域、时间 | 研究框架 |
| **Step 3** | 加载引用 | 按模式按需加载框架契约、分析方法、规范文件 | 方法准备 |
| **Step 4** | 收集数据 | 联网搜索 + 7 级数据源优先级 + 提取校验 | 结构化数据 |
| **Step 5** | 构建大纲 | 内部结构化大纲，框架隐身于叙事之后 | 章节蓝图 |
| **Step 6** | 创建图表 | chart_generator.py 渲染 200dpi PNG，断言式标题 | 3-19 张 PNG |
| **Step 7** | 撰写叙事 | 咨询风格：论断→证据→解读→启示 | Markdown 源文件 |
| **Step 8** | 格式转换 | MD → DOCX → PDF，图片物理嵌入 | 多格式报告 |
| **Step 9** | 质量验收 | 11 项清单 + 4 项自动验证 | 通过交付 |

### 模式路由速查

`mode_router.py` 通过关键词匹配自动识别模式。当置信度不足时，主动向用户确认：

| 用户输入示例 | 自动识别模式 | 输出格式默认 |
|:-----|:-----|:-----|
| "快速了解一下储能行业" | 速查模式 | DOCX |
| "新能源汽车行业完整分析" | 完整行业分析 | PDF |
| "中国消费零售市场洞察2025" | 市场洞察报告 | PDF |
| "人形机器人一级市场投资分析" | 一级市场研究 | PDF |
| "AI 大模型竞品对比" | 竞品分析 | DOCX |

---

## 核心功能矩阵

### 15 个引用文件体系

#### 基础契约（始终加载）

| 文件 | 控制维度 | 关键要求 |
|:-----|:---------|:---------|
| **framework_contract.md** | 分析框架 | 5 种模式的定义、7 级数据源优先级、共享证据规则 |
| **structure_contract.md** | 报告架构 | 各模式的章节结构、页数预算、架构顺序 |
| **style_contract.md** | 视觉体系 | `#C00000` 红色主色、字体层级、表格样式、图表规则 |
| **narrative_examples.md** | 叙事质量 | 论断→证据→解读→启示弧、正反示例、过渡句式 |
| **quality_checklist.md** | 验收标准 | 11 项交付前必检项目 |

#### 分析方法库（按模式按需加载）

| 文件 | 适用模式 | 核心内容 |
|:-----|:-----|:-----|
| **market_sizing.md** | 完整、洞察 | TAM/SAM/SOM、自上而下+自下而上交叉验证、7 级数据来源 |
| **category_growth.md** | 洞察 | 增长分解、量价矩阵、生命周期定位、品类四象限 |
| **channel_analysis.md** | 洞察 | 渠道份额+CAGR、迁移矩阵、效率对比、新兴渠道评估 |
| **consumer_behavior.md** | 洞察 | 三维分群、需求场景矩阵、购买旅程、人群画像构建 |
| **competitive_analysis.md** | 完整、竞品 | CR3/CR5/HHI、6 维雷达图、份额归因四效应、桥接图 |
| **insight_methodology.md** | 全部 | 5 步洞察流程、So What 检验、7 种对比类型、质量四标准 |
| **pevc_research.md** | 一级市场 | 投资论点、融资框架、退出路径、估值逻辑、风险清单 |

#### 高级参考

| 文件 | 用途 |
|:-----|:-----|
| **chart_creation_guide.md** | 9 种图表完整数据格式、断言式标题规则、密度规则（288 行） |
| **output_specs.md** | PDF/DOCX/PPTX 输出格式要求、字体嵌入、分辨率规范 |
| **sota_analysis.md** | 参考报告解构——封面/目录/图表/字体/颜色体系的行业最佳实践 |
| **mode_selection_matrix.md** | 自动模式推荐提示词映射表——Agent 匹配决策辅助 |
| **dual_style_reference.md** | 一级市场风格 A（深度 TMT）与风格 B（传统消费/医疗）的内容叙事选择 |
| **dual_structure_reference.md** | 一级市场结构 A（观点驱动）与结构 B（数据密集）的架构选择 |

### 增强功能脚本（9 个）

| 脚本 | 功能 | 为什么离了技能做不到 | 技术路径 |
|:-----|:-----|:-----|:-----|
| **mode_router.py** | 模式自动识别 | Agent 无法精确匹配 5 种模式的 30+ 关键词并计算置信度 | 关键词匹配 + 得分排名 + ask_user 机制 |
| **keyword_expander.py** | 10 维搜索词扩充 | 人工拆解搜索维度耗时且不完整 | 10 维度 × 3-4 搜索词/维度，Markdown/JSON 输出 |
| **chart_generator.py** | 9 种咨询级图表 | Agent 不掌握 matplotlib 红色视觉体系、断言式标题规则 | 200dpi / 中文兼容 / 9 种类型 / CLI 参数化 |
| **data_extractor.py** | 数据提取+校验+溯源 | 大模型无法精确提取文本中的结构化数据并做合理性校验 | 正则提取 + DataValidator 三层校验 + SourceTracker |
| **search_organizer.py** | 搜索自动分类 | 搜索结果手动整理耗时，无结构化分析数据 | 10 维度分类 + JSON 导出 + PEST/BCG/SWOT 结构化 |
| **funding_formatter.py** | 融资格式化 | CSV/JSON 转 Markdown 表格需脚本处理 | CSV/JSON → 标准化融资表格（日期/公司/轮次/金额/投资方/用途） |
| **report_converter.py** | MD→DOCX 图片嵌入 | 大模型无法操作 python-docx 实现物理嵌入 + CJK 字体 | 图片正则扫描 + 物理嵌入 + 缺失降级占位符 |
| **docx_to_pdf.py** | DOCX→PDF 排版保持 | Word COM 自动化非大模型能力范围 | pywin32 + Microsoft Word COM |
| **report_validator.py** | 4 项自动验证 | 人工逐项检查低效且易漏 | 图片存在性 / DOCX 嵌入 / 图表密度 / 未引用 PNG 检测 |

### 检查清单（11 项验收 + 4 项自动验证）

**人工验收（quality_checklist.md）**
- [ ] 模式和输出格式由用户明确选择
- [ ] 研究范围、地域、时间、受众清晰
- [ ] 红色视觉体系统一，无旧蓝色残留
- [ ] 图表为 matplotlib PNG 150+ dpi
- [ ] PPTX 幻灯片可编辑，非整页图片
- [ ] 关键数据有来源标注或标注为估计值
- [ ] 市场洞察报告使用叙事散文，非标签块
- [ ] 一级市场报告包含融资历史
- [ ] 竞品报告包含明确竞品集和对比维度
- [ ] 建议与证据挂钩，非泛泛建议

**自动验证（report_validator.py）**
- [ ] 图片文件存在性——扫描 Markdown 中所有 `![alt](path)` 引用
- [ ] DOCX 物理嵌入——解压检查 `word/media/` 目录
- [ ] 图表密度——至少每 2 页 1 张图
- [ ] 未引用图片检测——生成但未在 Markdown 中引用的 PNG

---

## 项目结构

```
industry-research/
├── SKILL.md                              # 技能定义文件（Agent 入口）
├── README.md                             # 本文件
│
├── scripts/                              # 增强功能脚本（9 个）
│   ├── mode_router.py                    # 模式自动识别 + 缺失参数确认
│   ├── keyword_expander.py               # 10 维度搜索关键词扩充
│   ├── chart_generator.py                # 9 种图表类型生成（200dpi / 红色视觉）
│   │                                     #   支持：bar_line / pie / stacked_bar / waterfall
│   │                                     #   multi_panel / line_annotated / horizontal_bar
│   │                                     #   radar / scatter
│   ├── data_extractor.py                 # 数据提取 + DataValidator + SourceTracker
│   │                                     #   9 种数据点类型 / 三级校验 / 来源可信度评级
│   ├── search_organizer.py               # 搜索结果自动分类 + 结构化导出
│   │                                     #   10 维度分类 / JSON 导出 / PEST/BCG/SWOT 格式化
│   ├── funding_formatter.py              # CSV/JSON 融资事件 → 标准化 Markdown 表格
│   ├── report_converter.py               # Markdown → DOCX（图片物理嵌入 / CJK 字体）
│   │                                     #   图片缺失红框占位符 / JPEG 格式扩展支持
│   ├── docx_to_pdf.py                    # DOCX → PDF（Windows Word COM 自动化）
│   ├── md_to_pdf.py                      # MD → PDF 备选（weasyprint，非 Windows 环境）
│   └── report_validator.py               # 4 项自动验证（图片 / 嵌入 / 密度 / 未引用）
│
├── references/                           # 引用文件（15 个 .md）
│   ├── framework_contract.md             # 5 种模式分析框架 + 证据规则
│   ├── structure_contract.md             # 报告章节架构契约
│   ├── style_contract.md                 # 红色视觉体系规范
│   ├── mode_selection_matrix.md          # 自动模式推荐映射表
│   ├── chart_creation_guide.md           # 9 种图表完整规范（288 行）
│   ├── output_specs.md                   # PDF/DOCX/PPTX 输出规范
│   ├── quality_checklist.md              # 11 项质量验收清单
│   ├── narrative_examples.md             # 咨询叙事正反示例 + 过渡句式
│   ├── sota_analysis.md                  # 行业最佳实践参考报告解构
│   ├── dual_style_reference.md           # 一级市场风格 A/B 选择
│   ├── dual_structure_reference.md       # 一级市场结构 A/B 选择
│   │
│   └── analysis_methods/                 # 分析方法库（7 个）
│       ├── market_sizing.md              # 市场规模测算
│       ├── category_growth.md            # 品类增长分析
│       ├── channel_analysis.md           # 渠道分析
│       ├── consumer_behavior.md          # 消费者行为分析
│       ├── competitive_analysis.md       # 竞争分析
│       ├── insight_methodology.md        # 洞察方法论
│       └── pevc_research.md              # PE/VC 研究方法
│
└── test_output/                          # 测试输出（5 个模式 + 1 个端到端）
    ├── mode1_quick/                      # 速查模式：新能源汽车速查卡
    ├── mode2_full/                       # 完整行业分析：AI 芯片行业报告（BCG/SWOT/PEST）
    ├── mode3_insight/                    # 市场洞察：消费零售洞察（瀑布图/渠道迁移/品类散点）
    ├── mode4_pevc/                       # 一级市场：人形机器人投资研究（融资排名/竞品雷达）
    ├── mode5_comp/                       # 竞品分析：AI 大模型竞品矩阵（雷达/水平条/散点）
    ├── e2e_new_energy/                   # 端到端：新能源汽车完整报告（376 行 / 6 张图表）
    └── _integration_test/                # 集成测试：全流程自动化验证脚本
```

---

## 输出成果展示

### 报告章节结构（完整行业分析）

| 章节 | 内容 | 页数预算 |
|:-----|:-----|:---------|
| 封面 | 标题 + 副标题 + 日期 + 红色视觉 | 1 页 |
| 目录 | 结构化章节导航 | 1 页 |
| 执行摘要 | 核心发现 + 关键数据 + 投资建议 | 1 页 |
| 1. 行业概览 | 定义、边界、发展阶段、核心特征 | 1-2 页 |
| 2. 市场规模 | 全球/中国市场规模、增长率、细分市场 | 2-3 页 |
| 3. 产业链分析 | 上游/中游/下游、价值分布、利润池 | 2-3 页 |
| 4. 竞争格局 | 头部玩家、市场份额、波特五力 | 2-3 页 |
| 5. PEST 环境 | 政治/经济/社会/技术四维度 | 2-3 页 |
| 6. SWOT 战略 | 优势/劣势/机会/威胁 + 交叉策略 | 1-2 页 |
| 7. 趋势展望 | 短期/中期/长期趋势、风险提示 | 1-2 页 |
| 附录 | 数据来源、方法论说明 | 1-2 页 |

### 9 种图表类型

| 图表类型 | 适用场景 | 使用频率 |
|:-----|:-----|:-----|
| **bar_line** | 柱形图+增长折线双轴——市场规模与增长率 | 极高 |
| **pie** | 环形图——市场份额分布 | 高 |
| **stacked_bar** | 堆叠百分比——渠道份额/品类构成 | 高 |
| **waterfall** | 瀑布/桥接——市场份额归因分析 | 中（洞察模式） |
| **line_annotated** | 标注折线——关键时间节点趋势 | 中 |
| **horizontal_bar** | 水平条形——公司/品牌排名 | 高 |
| **radar** | 雷达/蛛网——多维度能力评分 | 中（竞品模式） |
| **scatter** | 四象限散点——定位矩阵/品类分析 | 中（洞察/竞品模式） |
| **multi_panel** | 2×2 多面板——多指标对比 | 低（附录/深度分析） |

### 配色方案（统一红色视觉）

| 用途 | 色值 | 场景 |
|:-----|:-----|:-----|
| 主色/重点线 | `#C00000` | 封面、章节标题、重点折线、关键数据高亮 |
| 辅助色 2 | `#1F4E79` | 对比方法/次要数据系列 |
| 辅助色 3 | `#F2A900` | 第三数据系列/标注 |
| 辅助色 4 | `#7F7F7F` | 参考线/网格线/辅助信息 |
| 图表系列 | 8 色轮换 | 多系列图表自动配色 |
| 来源标注 | `#999999` | 图表下方数据来源，斜体 8pt |

### 图表规范要点

| 元素 | 位置 | 格式要求 |
|:-----|:-----|:---------|
| 图表标题 | 图表上方 | 断言式（"渗透率达 53.9% 首超燃油车"），`#C00000` 粗体 |
| 图表图片 | 正文引用段落后 | 200dpi，物理嵌入 DOCX |
| 数据来源 | 图表下方 | `#999999` 斜体 8pt |
| 正文引用 | "（见图 X）" | 紧邻图表首次引用位置 |
| 密度规则 | 每 2 页 ≥ 1 张 | 每页 1-2 张为理想状态 |

---

## 独立使用脚本

```python
# 1. 模式识别
import sys
sys.path.insert(0, './scripts')
from mode_router import classify_request

result = classify_request("帮我分析一下新能源汽车行业的竞争格局和市场份额")
# {"mode": "竞品分析", "output_format": "PDF", "confidence": 2, ...}

# 2. 图表生成
# 命令行：
# python scripts/chart_generator.py bar_line --data chart_data.json --output market_trend.png --title "渗透率达53.9%首超燃油车"
# python scripts/chart_generator.py radar --data radar_data.json --output competition_radar.png --title "AI大模型六维能力雷达图"
# python scripts/chart_generator.py scatter --data scatter_data.json --output category_scatter.png --title "品类四象限：增长潜力 vs 市场集中度"

# 3. 数据提取与校验
# python scripts/data_extractor.py extract uploaded_report.txt
# python scripts/data_extractor.py validate extracted_data.json
# python scripts/data_extractor.py track sources.json

# 4. 搜索整理
# python scripts/search_organizer.py "新能源汽车" summary
# python scripts/search_organizer.py "新能源汽车" export --output structured_data.json

# 5. 格式转换
# python scripts/report_converter.py report.md --format docx --output report.docx
# python scripts/docx_to_pdf.py report.docx report.pdf

# 6. 自动验证
# python scripts/report_validator.py report.md report.docx
# 输出：4 项检查 PASS/FAIL 状态
```

---

## 适用场景

| 场景 | 推荐模式 | 推荐输出 | 预期产出 |
|:-----|:-----|:-----|:-----|
| 会前快速背调 | 速查模式 | DOCX | 1-3 页简报，含核心数据和风险 |
| 深度行业研究 | 完整行业分析 | PDF | 15-35 页报告，PEST/BCG/SWOT 全覆盖 |
| 高管战略决策 | 完整行业分析 | PDF + DOCX | 可编辑文档 + 打印级 PDF |
| 市场机会扫描 | 市场洞察报告 | PDF | 咨询级洞察报告，消费/渠道/竞争三维分析 |
| PE/VC 投资备忘录 | 一级市场研究 | PDF | 融资轨迹、估值分析、退出路径判断 |
| 竞品战略制定 | 竞品分析 | DOCX | 6 维能力评分、SWOT 矩阵、竞争策略建议 |
| 内部研究归档 | 完整行业分析 | DOCX | 可编辑文档，便于后续更新和二次分析 |
| 投资汇报演示 | 完整行业分析 | PDF | 打印级排版，专业红色视觉 |

---

## 适用限制

本技能**不适用**于以下场景：

- 实时行情数据或股票交易分析
- 财务建模（如 DCF 估值、三表模型）
- 法务合规尽调报告
- 技术工程规格文档
- 社交媒体短文或推文类内容
- 非中英文的多语言报告

---

## 许可证

MIT License — 可自由使用、修改和分发，需保留原作者版权声明。

---

## 免责声明

1. **内容真实性**：本 Skill 生成的是结构化行业研究框架，分析基于公开信息和网络数据。投资决策请结合专业判断和一手信源。
2. **数据时效性**：分析数据基于报告生成时的可用信息。市场和政策环境可能已发生变化，重大决策前请核实最新数据。
3. **格式兼容性**：DOCX 格式适用于编辑和审阅。PDF 优先通过 Word COM 转换以保证排版一致性，非 Windows 环境下的 weasyprint 备选方案可能在中文排版上有细微差异。
4. **图表渲染**：matplotlib 生成的图表为高保真示意图。如需印刷级图表，可用原始数据在专业工具中重新渲染。
