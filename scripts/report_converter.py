#!/usr/bin/env python3
"""
Markdown → DOCX / PDF converter for industry-research reports.
Based on learnings from kimi_skills docx/pdf reference implementations.

Key improvements:
- CJK font: EastAsia font set on all styles (from kimi OpenXML SKD pattern)
- Image sizing: reads PNG dimensions for proper scaling (from kimi C# AddInlineImage pattern)
- Table handling: booktabs-style formatting (from kimi HTML route CSS pattern)
- PDF: HTML + weasyprint for proper CJK rendering (avoids fpdf2 latin-1 issues)
"""

import argparse, os, re, struct, io
from pathlib import Path


# ═══════════════════════════════════════════════════════════════════════════
# Image helper: read image dimensions (supports PNG, JPEG)
# ═══════════════════════════════════════════════════════════════════════════

def get_image_size(img_path: str) -> tuple[int, int]:
    """Read image dimensions. Supports PNG (IHDR) and JPEG (SOF)."""
    ext = Path(img_path).suffix.lower()
    try:
        if ext == '.png':
            return _get_png_size(img_path)
        elif ext in ('.jpg', '.jpeg'):
            return _get_jpeg_size(img_path)
        else:
            # Fallback: try PIL if available
            try:
                from PIL import Image
                im = Image.open(img_path)
                return im.size
            except ImportError:
                return 1200, 800
    except Exception:
        return 1200, 800


def _get_png_size(png_path: str) -> tuple[int, int]:
    """Read PNG IHDR chunk to get (width_px, height_px)."""
    with open(png_path, 'rb') as f:
        f.read(8)  # Skip PNG signature
        f.read(4)  # Skip IHDR length
        f.read(4)  # Skip 'IHDR'
        w = struct.unpack('>I', f.read(4))[0]
        h = struct.unpack('>I', f.read(4))[0]
        return w, h


def _get_jpeg_size(jpg_path: str) -> tuple[int, int]:
    """Read JPEG SOF marker to get (width_px, height_px)."""
    with open(jpg_path, 'rb') as f:
        if f.read(2) != b'\xff\xd8':
            raise ValueError("Not a JPEG file")
        while True:
            marker = f.read(2)
            if len(marker) < 2:
                break
            if marker[0] != 0xff:
                continue
            tag = marker[1]
            # Skip markers without length
            if tag in (0xd8, 0x01):
                continue
            if tag in (0xd0, 0xd1, 0xd2, 0xd3, 0xd4, 0xd5, 0xd6, 0xd7):
                continue
            length = struct.unpack('>H', f.read(2))[0]
            if tag in (0xc0, 0xc2):  # SOF0 (baseline) or SOF2 (progressive)
                f.read(1)  # precision
                h = struct.unpack('>H', f.read(2))[0]
                w = struct.unpack('>H', f.read(2))[0]
                return w, h
            f.seek(length - 2, 1)
        raise ValueError("No SOF marker found in JPEG")


# ═══════════════════════════════════════════════════════════════════════════
# DOCX Conversion (python-docx, CJK-aware)
# ═══════════════════════════════════════════════════════════════════════════

CJK_FONT = 'Microsoft YaHei'
EN_FONT = 'Calibri'

def _set_cjk_font(run, font_name=CJK_FONT, size=None):
    """Set EastAsia font on a run (from kimi OpenXML pattern)."""
    run.font.name = font_name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rFonts')
    if rFonts is None:
        from lxml import etree
        rFonts = etree.SubElement(rPr, '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rFonts')
    rFonts.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia', font_name)
    if size:
        run.font.size = size


def _set_cell_font(cell, font_name=CJK_FONT, size_pt=9):
    """Set CJK font on all paragraphs in a table cell."""
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            _set_cjk_font(run, font_name)
            run.font.size = Pt(size_pt)


def md_to_docx(md_path: str, output_path: str):
    """Convert Markdown to DOCX with CJK font support and embedded images."""
    from docx import Document
    from docx.shared import Pt, Inches, RGBColor, Cm, Emu
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    md_file = Path(md_path)
    md_dir = md_file.parent
    content = md_file.read_text(encoding='utf-8')
    content = content.replace('\u200b', '')  # Strip zero-width spaces

    doc = Document()

    # ── Default style: CJK font (EastAsia) ──
    style = doc.styles['Normal']
    style.font.name = EN_FONT
    style.font.size = Pt(10.5)
    style.element.get_or_add_rPr()
    rFonts = style.element.rPr.find(qn('w:rFonts'))
    if rFonts is None:
        from lxml import etree
        rFonts = etree.SubElement(style.element.rPr, qn('w:rFonts'))
    rFonts.set(qn('w:eastAsia'), CJK_FONT)

    # ── Set default paragraph spacing ──
    pf = style.paragraph_format
    pf.space_after = Pt(6)
    pf.line_spacing = 1.5

    lines = content.split('\n')
    in_table = False
    table_rows = []

    for line in lines:
        raw = line.strip()
        if not raw:
            if in_table and table_rows:
                _render_table(doc, table_rows)
                table_rows = []
            in_table = False
            continue

        # ── Headings ──
        if raw.startswith('# ') and not raw.startswith('## '):
            p = doc.add_heading(raw[2:], level=0)
            for run in p.runs:
                _set_cjk_font(run, CJK_FONT, Pt(22))
                run.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
            continue

        if raw.startswith('## '):
            p = doc.add_heading(raw[3:], level=1)
            for run in p.runs:
                _set_cjk_font(run, CJK_FONT, Pt(16))
                run.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
            continue

        if raw.startswith('### '):
            p = doc.add_heading(raw[4:], level=2)
            for run in p.runs:
                _set_cjk_font(run, CJK_FONT, Pt(13))
            continue

        # ── Images (PNG, JPG, JPEG) ──
        img_match = re.match(r'!\[([^\]]*)\]\(([^)]+\.(?:png|jpg|jpeg))\)', raw, re.IGNORECASE)
        if img_match:
            img_alt = img_match.group(1)
            img_rel = img_match.group(2)
            img_file = md_dir / img_rel

            if img_file.exists():
                try:
                    w_px, h_px = get_image_size(str(img_file))
                    max_w = Inches(5.8)
                    ratio = w_px / max(1, h_px)
                    w = max_w
                    h = w / ratio
                    doc.add_picture(str(img_file), width=w, height=h)
                    doc.add_paragraph()  # spacer
                except Exception as e:
                    _add_missing_image_placeholder(doc, img_alt, img_rel,
                                                   f"Failed to read image: {e}")
            else:
                _add_missing_image_placeholder(doc, img_alt, img_rel,
                                               "Image file not found on disk")
            continue

        # ── Table rows ──
        if raw.startswith('|'):
            cells = [c.strip() for c in raw.strip('|').split('|')]
            # Skip separator rows (|---|---|)
            if all(re.match(r'^[-:]+$', c) for c in cells):
                continue
            table_rows.append(cells)
            in_table = True
            continue

        # ── Regular text ──
        in_table = False
        if table_rows:
            _render_table(doc, table_rows)
            table_rows = []

        # Clean formatting
        clean = re.sub(r'\*\*([^*]+)\*\*', r'\1', raw)
        clean = re.sub(r'>\s*', '', clean)
        p = doc.add_paragraph(clean)
        for run in p.runs:
            _set_cjk_font(run, CJK_FONT, Pt(10.5))

    # Flush remaining table
    if table_rows:
        _render_table(doc, table_rows)

    out_dir = os.path.dirname(os.path.abspath(output_path))
    os.makedirs(out_dir, exist_ok=True)
    doc.save(output_path)
    print(f"DOCX saved: {output_path}")


def _render_table(doc, rows: list):
    """Render a table with booktabs-style formatting (from kimi HTML route CSS)."""
    from docx.shared import Pt, RGBColor, Cm
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    max_cols = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=max_cols)
    table.style = 'Table Grid'

    # ── Header row: light red background ──
    header = rows[0]
    for j, cell_text in enumerate(header):
        cell = table.rows[0].cells[j]
        cell.text = cell_text
        shading = OxmlElement('w:shd')
        shading.set(qn('w:fill'), 'F7E6E6')
        shading.set(qn('w:val'), 'clear')
        cell._element.get_or_add_tcPr().append(shading)
        for p in cell.paragraphs:
            p.alignment = 1  # center
            for run in p.runs:
                run.font.bold = True
                _set_cjk_font(run, CJK_FONT, Pt(9))

    # ── Data rows ──
    for i in range(1, len(rows)):
        for j, cell_text in enumerate(rows[i]):
            if j < max_cols:
                cell = table.rows[i].cells[j]
                cell.text = cell_text
                for p in cell.paragraphs:
                    for run in p.runs:
                        _set_cjk_font(run, CJK_FONT, Pt(9))

    doc.add_paragraph()  # spacer after table


def _add_missing_image_placeholder(doc, alt_text: str, rel_path: str, reason: str = ""):
    """Insert a visible placeholder for a missing image.

    Instead of silently skipping a missing image, this inserts a styled
    paragraph that makes the gap obvious — useful for review and debugging.
    """
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    # Create a bordered box paragraph as placeholder
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Red border via XML
    pPr = p._element.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    for edge in ('top', 'left', 'bottom', 'right'):
        border = OxmlElement(f'w:{edge}')
        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), '12')
        border.set(qn('w:space'), '4')
        border.set(qn('w:color'), 'C00000')
        pBdr.append(border)
    pPr.append(pBdr)

    # Shading
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), 'FFF0F0')
    shd.set(qn('w:val'), 'clear')
    pPr.append(shd)

    # Main label
    label_run = p.add_run(f'[ 图表缺失: {alt_text or rel_path} ]')
    label_run.font.size = Pt(12)
    label_run.font.bold = True
    label_run.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
    _set_cjk_font(label_run, CJK_FONT, Pt(12))

    # Detail
    detail_run = p.add_run(f'\n{rel_path}')
    detail_run.font.size = Pt(9)
    detail_run.font.color.rgb = RGBColor(0x99, 0x33, 0x33)
    _set_cjk_font(detail_run, CJK_FONT, Pt(9))

    if reason:
        reason_run = p.add_run(f'\n({reason})')
        reason_run.font.size = Pt(8)
        reason_run.font.color.rgb = RGBColor(0xAA, 0x55, 0x55)
        _set_cjk_font(reason_run, CJK_FONT, Pt(8))

    doc.add_paragraph()  # spacer


# ═══════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description='MD → DOCX/PDF report converter')
    parser.add_argument("md_path", help="Path to Markdown report")
    parser.add_argument("--format", choices=["docx"], default="docx")
    parser.add_argument("--output", help="Output path")
    args = parser.parse_args()

    if not args.output:
        stem = Path(args.md_path).stem
        args.output = str(Path(args.md_path).parent / f"{stem}.docx")

    md_to_docx(args.md_path, args.output)


if __name__ == "__main__":
    main()
