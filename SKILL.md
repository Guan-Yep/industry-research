---
name: industry-research
description: 生成专业行业研究、市场洞察、一级市场研究、竞品分析和趋势研判报告。Use when Codex needs to create PDF, DOCX, or PPTX deliverables for industry analysis; market insight reports; PE/VC primary market research; competitor analysis; quick industry briefings; executive summaries; investment memos; or research reports with matplotlib PNG charts, structured data sourcing, and professional consulting-style narrative. If the user has not specified the report mode or output format, this skill requires asking concise questions to choose mode and PDF/DOCX/PPTX.
---

# Red Industry Research

## Core Rule

Create self-contained professional research deliverables with a unified red visual system. Do not use the old image-only PPT workflow. Do not use Mermaid or ASCII charts. Use editable report structures and matplotlib-rendered PNG charts at 150 DPI or higher.

## First Interaction

Extract these parameters from the user request:

- Research subject: industry, company set, market, technology, or investment theme.
- Mode: `速查模式`, `完整行业分析`, `市场洞察报告`, `一级市场研究`, or `竞品分析`.
- Output format: `PDF`, `DOCX`, or `PPTX`.
- Audience: executive, investment committee, strategy team, product team, or general research.
- Scope: geography, time range, depth, page count, and whether web research or user-provided data should be used.

If mode or output format is missing, ask the user to choose before producing the deliverable:

```text
请确认两个选项：
1. 研究模式：速查模式 / 完整行业分析 / 市场洞察报告 / 一级市场研究 / 竞品分析
2. 输出格式：PDF / DOCX / PPTX
```

Do not silently default these two choices unless the user explicitly asks Codex to choose.

## Mode Routing

Load `references/mode_selection_matrix.md` when the user intent is ambiguous.

| Mode | Use For | Main Output |
|---|---|---|
| 速查模式 | quick brief, one-page background, pre-meeting scan | 1-3 page briefing |
| 完整行业分析 | broad industry report with frameworks | 15-35 page report |
| 市场洞察报告 | consulting-style market opportunity, consumer/channel/competition insight | polished insight report |
| 一级市场研究 | PE/VC, investment memo, financing history, TMT or traditional sector research | investment research report |
| 竞品分析 | competitor landscape, positioning, SWOT comparison, feature or business model comparison | competitor matrix report |

## Workflow

1. Confirm mode and output format if missing.
2. Define research scope and evidence requirements.
3. Load the relevant framework references:
   - `references/framework_contract.md` first — for mode routing and evidence rules.
   - Then load ONLY the analysis methods relevant to the selected mode (see table in framework_contract.md). Do NOT load all method files.
   - `references/structure_contract.md` for report architecture.
   - `references/style_contract.md` for red visual identity.
   - `references/chart_creation_guide.md` before creating any chart.
   - `references/output_specs.md` before producing PDF, DOCX, or PPTX.
   - `references/narrative_examples.md` for consulting-style narrative writing examples (positive vs negative examples).
   - `references/sota_analysis.md` for understanding the design principles behind the visual and structural choices.
4. Collect or organize data. Prefer official, regulatory, company, association, reputable research, and clearly dated sources.
5. Build an internal structured outline first. Keep frameworks invisible in the final prose unless the chosen mode requires framework labels.
6. Create charts as embedded PNG images using matplotlib at 150+ DPI. Use `scripts/chart_generator.py` when useful. It supports 9 chart types: bar_line, pie, stacked_bar, waterfall, multi_panel, line_annotated, horizontal_bar, radar, scatter.
   **CRITICAL — 图表 = 论据**: 图表是报告论据的主要视觉证据。仅含表格而无图表图片的报告不达标。每个量化论断都应有对应图表支撑。图表标题必须为断言式而非描述式。密度规则：最低每 2 个内容页 1 张图表，理想每页 1-2 张，最大每页 3 张（仅附录/对比章节）。摘要部分不含图表。
   **CRITICAL: Every chart generated MUST be embedded in the report Markdown with `![assertion_caption](chart.png)`. Do not leave generated PNGs unreferenced. Each major section should have at least 1 chart.**
7. Write in professional narrative form. For market insight reports, avoid bullet-heavy output in body prose.
8. **Generate the deliverable in Markdown first**, then convert to the requested format:
   - Markdown is the source format. Save as `.md` with charts in the same directory.
   - To produce **DOCX**: run `python scripts/report_converter.py report.md --format docx --output report.docx`
   - To produce **PDF**: first generate DOCX, then run `python scripts/docx_to_pdf.py report.docx report.pdf`
   - If `pywin32`/Word COM is unavailable for PDF, fall back to `python scripts/md_to_pdf.py report.md -o report.pdf` (requires weasyprint + GTK runtime).
9. Run the quality checklist in `references/quality_checklist.md`. **Before declaring done, verify: all generated PNGs are referenced in the Markdown, DOCX opens correctly with embedded images, PDF renders Chinese text properly.**

## Script Use

Use only the necessary scripts in `scripts/`:

### 模式识别

- `mode_router.py`: classify user intent and identify missing mode/output choices.
- `keyword_expander.py`: expand industry name into multi-dimension search keywords (10 dimensions × 3-4 queries per dimension).

### 图表生成

- `chart_generator.py`: render red-themed matplotlib PNG charts at 150+ DPI. Supports 9 chart types: bar_line, pie, stacked_bar, waterfall, multi_panel, line_annotated, horizontal_bar, radar, scatter.

### 数据格式化与整理

- `funding_formatter.py`: normalize PE/VC financing events into a clean Markdown table.
- `search_organizer.py`: organize web search results into structured summaries by category.
- `data_extractor.py`: extract, validate, and track source attribution for structured data from user-uploaded reports.

### 格式转换（Markdown → DOCX/PDF）

- `report_converter.py`: convert Markdown report to DOCX with CJK font (EastAsia), embedded PNG images, and booktabs-style tables. Requires `python-docx`.
- `docx_to_pdf.py`: convert DOCX to PDF via Microsoft Word COM automation. Requires `pywin32` + Microsoft Word installed.
- `md_to_pdf.py`: convert Markdown directly to PDF via HTML+weasyprint (alternative when Word COM is unavailable). Requires `weasyprint` + GTK runtime.

Do not call old `mermaid_generator.py`, `ascii_charts.py`, or image-PPT generators from earlier skills.

## Output Requirements

Always follow these rules:

- Use red as the primary visual accent, with `#C00000` as the default main red.
- Keep one coherent visual identity across cover, headings, charts, tables, and PPT slides.
- Use actual chart images, not text diagrams. Charts are evidence, not decoration — every quantitative claim needs visual support.
- Include source notes for key data points and charts.
- For PPTX, build editable slides with text boxes, tables, and images; do not produce a deck made only from full-slide images.
- For PDF/DOCX, embed charts directly near the relevant analysis.
- **All generated PNG charts must appear as `![assertion_caption](file.png)` in the Markdown source. Generated-but-unused charts are a quality defect.**
- Chart titles must be **assertion-style** (e.g., "渗透率达53.9%首超燃油车"), not descriptive labels (e.g., "渗透率趋势图").
- If a dependency for local packaging is unavailable, explain the limitation and still produce the best available source artifact for conversion.

## 依赖说明

| 依赖 | 用途 | 必需？ | 安装方式 |
|------|------|:--:|------|
| python-docx | Markdown → DOCX 转换 | ✅ 是 | `pip install python-docx` |
| matplotlib + numpy | 图表渲染 (chart_generator.py) | ✅ 是 | `pip install matplotlib numpy` |
| pywin32 + Microsoft Word | DOCX → PDF 转换 (推荐) | 🟡 PDF输出时需要 | `pip install pywin32` |
| weasyprint + GTK runtime | MD → PDF 直接转换 (备选) | 🟢 可选 | `pip install weasyprint` + 安装 GTK3 运行时 |
| Pandoc | MD → DOCX 转换 (更优，图片嵌入/CJK更稳定) | 🟢 推荐但非必需 | `choco install pandoc` 或 https://pandoc.org |

> **推荐方案**：若有 Pandoc，用它做 MD→DOCX 转换（`pandoc input.md -o output.docx --resource-path=.`），图片嵌入和 CJK 字体处理更可靠。若无 Pandoc，使用内置的 `report_converter.py`（基于 python-docx）。PDF 优先通过 Word COM 转换 DOCX→PDF，保持排版一致性。

## 适用限制

本技能**不适用**于以下场景：

- 实时行情数据或股票交易分析
- 财务建模（如 DCF 估值、三表模型等）
- 法务合规尽调报告
- 学术论文写作（请使用 sci-paper-writing 技能）
- 技术工程规格文档
- 社交媒体短文或推文类内容
- 非中文/英文的多语言报告

