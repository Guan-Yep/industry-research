#!/usr/bin/env python3
"""Markdown → HTML → PDF converter for industry-research reports."""
import argparse, re, base64
from pathlib import Path

CSS = """
@page { size: A4; margin: 2.5cm 2cm; @bottom-center { content: counter(page); font-size: 9pt; color: #999; } }
body { font-family: 'Microsoft YaHei', 'SimHei', sans-serif; font-size: 10.5pt; color: #222; line-height: 1.7; }
h1 { font-size: 20pt; color: #C00000; border-bottom: 2px solid #C00000; padding-bottom: 6pt; margin-top: 24pt; }
h2 { font-size: 15pt; color: #C00000; margin-top: 18pt; }
h3 { font-size: 12pt; color: #333; }
table { border-collapse: collapse; width: 100%; margin: 12pt 0; font-size: 9pt; }
th { background: #F7E6E6; font-weight: bold; padding: 6pt 8pt; border-top: 2px solid #333; border-bottom: 1px solid #999; text-align: center; }
td { padding: 4pt 8pt; border-bottom: 1px solid #D9D9D9; }
img { max-width: 100%; height: auto; display: block; margin: 10pt auto; }
blockquote { border-left: 3px solid #C00000; padding-left: 12pt; color: #555; margin: 10pt 0; }
p { margin: 4pt 0; text-indent: 0; }
ul, ol { margin: 4pt 0; padding-left: 20pt; }
"""

def md_to_html(md_path: str) -> str:
    import markdown
    md_file = Path(md_path)
    md_dir = md_file.parent
    text = md_file.read_text(encoding='utf-8')

    # Convert relative image paths to absolute
    def replace_img(m):
        alt = m.group(1)
        rel = m.group(2)
        img_path = md_dir / rel
        if img_path.exists():
            with open(img_path, 'rb') as f:
                b64 = base64.b64encode(f.read()).decode()
            ext = img_path.suffix.lower().replace('.jpg', 'jpeg').lstrip('.')
            return f'<img src="data:image/{ext};base64,{b64}" alt="{alt}" style="max-width:100%">'
        return f'<p style="color:red">[Image not found: {rel}]</p>'

    text = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', replace_img, text)

    html = markdown.markdown(text, extensions=['tables', 'fenced_code'])
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{html}</body></html>"""

def md_to_pdf(md_path: str, output_path: str):
    from weasyprint import HTML
    html = md_to_html(md_path)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    HTML(string=html).write_pdf(output_path)
    print(f"PDF saved: {output_path}")

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('md_path')
    p.add_argument('-o', '--output', required=True)
    args = p.parse_args()
    md_to_pdf(args.md_path, args.output)
