#!/usr/bin/env python3
"""
Report Validator: automated quality inspection for industry-research reports.

Validates:
    1. Image file existence: every ![alt](path) in Markdown must point to a real file
    2. Physical image embedding: DOCX must contain images in word/media/, not just text refs
    3. Chart density: at least 1 chart per 2 content pages (per chart_creation_guide.md)
    4. Unused image detection: PNG files in output dir that are NOT referenced in Markdown

Usage:
    python report_validator.py report.md                          # validate markdown only
    python report_validator.py report.md --docx report.docx        # validate markdown + DOCX
    python report_validator.py report.md --docx report.docx --json # JSON output
    python report_validator.py report.md --check-unused            # also flag unreferenced PNGs

Dependencies:
    python-docx
"""

import argparse
import json
import os
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


class ReportValidator:
    """Validator for industry-research Markdown reports and DOCX deliverables."""

    def __init__(self, md_path: str):
        self.md_path = Path(md_path)
        self.md_dir = self.md_path.parent
        self.content = self.md_path.read_text(encoding='utf-8')
        self.content = self.content.replace('\u200b', '')  # strip zero-width spaces
        self.issues = []
        self.warnings = []
        self.stats = {
            'md_file': str(self.md_path),
            'md_lines': len(self.content.split('\n')),
        }

    # ═══════════════════════════════════════════════════════════════════
    # Logging
    # ═══════════════════════════════════════════════════════════════════

    def _log(self, severity: str, category: str, message: str):
        entry = {'severity': severity, 'category': category, 'message': message}
        if severity in ('ERROR', 'FAIL'):
            self.issues.append(entry)
        else:
            self.warnings.append(entry)

    # ═══════════════════════════════════════════════════════════════════
    # Check 1: Image file existence
    # ═══════════════════════════════════════════════════════════════════

    def check_image_existence(self):
        """Verify every ![alt](path) in Markdown points to an existing file."""
        print("  [Check 1] Image File Existence...")

        # Match all image references: ![alt](path.ext)
        img_refs = re.findall(r'!\[([^\]]*)\]\(([^)]+)\)', self.content)
        self.stats['image_references'] = len(img_refs)

        if not img_refs:
            self._log('WARNING', 'Image',
                      'No image references found in Markdown. '
                      'Per SKILL.md, every quantitative claim needs chart support.')
            return

        found = 0
        missing = []
        for alt_text, rel_path in img_refs:
            img_file = self.md_dir / rel_path
            if img_file.exists():
                found += 1
            else:
                missing.append({'alt': alt_text, 'path': rel_path})

        self.stats['images_found'] = found
        self.stats['images_missing'] = len(missing)

        if missing:
            for m in missing:
                self._log('ERROR', 'Image',
                          f'Referenced image NOT FOUND: "{m["alt"]}" → {m["path"]}')
        else:
            print(f"    PASS: {found}/{len(img_refs)} image file(s) exist on disk")

    # ═══════════════════════════════════════════════════════════════════
    # Check 2: Physical image embedding in DOCX
    # ═══════════════════════════════════════════════════════════════════

    def check_docx_embedding(self, docx_path: str):
        """Verify DOCX contains physically embedded images in word/media/."""
        print(f"  [Check 2] DOCX Image Embedding ({docx_path})...")

        docx_file = Path(docx_path)
        if not docx_file.exists():
            self._log('ERROR', 'DOCX', f'DOCX file not found: {docx_path}')
            return

        try:
            with zipfile.ZipFile(docx_file, 'r') as zf:
                media_files = [f for f in zf.namelist()
                               if f.startswith('word/media/') and not f.endswith('/')]
                self.stats['docx_media_count'] = len(media_files)

                if len(media_files) == 0:
                    self._log('ERROR', 'DOCX',
                              f'ZERO images embedded in DOCX (word/media/ is empty). '
                              f'All charts must be physically embedded via add_picture().')
                else:
                    print(f"    PASS: {len(media_files)} image(s) physically embedded in DOCX")

                # Cross-check: do we have more refs than embeds?
                md_refs = self.stats.get('image_references', 0)
                if md_refs > len(media_files):
                    self._log('WARNING', 'DOCX',
                              f'Markdown has {md_refs} image reference(s) but DOCX only has '
                              f'{len(media_files)} embedded image(s). '
                              f'Possible missing: {md_refs - len(media_files)}')

        except zipfile.BadZipFile:
            self._log('ERROR', 'DOCX', f'Not a valid DOCX/ZIP file: {docx_path}')
        except Exception as e:
            self._log('ERROR', 'DOCX', f'Failed to inspect DOCX: {e}')

    # ═══════════════════════════════════════════════════════════════════
    # Check 3: Chart density (at least 1 chart per 2 content pages)
    # ═══════════════════════════════════════════════════════════════════

    def check_chart_density(self):
        """Verify chart density: minimum 1 chart per 2 content pages."""
        print("  [Check 3] Chart Density...")

        img_count = self.stats.get('image_references', 0)

        # Estimate content pages from line count (~40 lines/page for CN text)
        total_lines = self.stats['md_lines']
        # Exclude blank lines and very short lines (headings)
        content_lines = sum(1 for l in self.content.split('\n')
                            if len(l.strip()) > 20)
        est_pages = max(1, content_lines / 40)
        self.stats['estimated_content_pages'] = round(est_pages, 1)

        if est_pages <= 2:
            print(f"    PASS: {img_count} chart(s) for ~{est_pages:.1f} pages (brief report)")
            return

        min_charts = max(1, int(est_pages / 2))
        density = img_count / est_pages

        self.stats['chart_density'] = round(density, 2)
        self.stats['min_charts_required'] = min_charts

        if img_count < min_charts:
            self._log('ERROR', 'Chart',
                      f'Chart density too low: {img_count} chart(s) for ~{est_pages:.1f} pages '
                      f'(minimum {min_charts} required, 1 per 2 pages per SKILL.md). '
                      f'Current density: {density:.2f} charts/page')
        else:
            print(f"    PASS: {img_count} chart(s) for ~{est_pages:.1f} pages "
                  f"(density: {density:.2f}, min: {min_charts})")

    # ═══════════════════════════════════════════════════════════════════
    # Check 4: Unused image detection
    # ═══════════════════════════════════════════════════════════════════

    def check_unused_images(self):
        """Detect PNG files in the output directory NOT referenced in Markdown."""
        print("  [Check 4] Unused Image Detection...")

        # All PNG files in markdown directory
        png_files = sorted(self.md_dir.glob('*.png'))
        if not png_files:
            print("    INFO: No PNG files in output directory")
            return

        # All referenced paths from markdown
        refs = re.findall(r'!\[[^\]]*\]\(([^)]+)\)', self.content)
        ref_basenames = {Path(r).name for r in refs}

        unused = [p for p in png_files if p.name not in ref_basenames]
        self.stats['total_png_files'] = len(png_files)
        self.stats['unused_png_files'] = len(unused)

        if unused:
            for p in unused:
                self._log('WARNING', 'Image',
                          f'PNG file NOT referenced in report: {p.name}. '
                          f'Per SKILL.md, all generated PNGs must appear as ![caption](file.png).')
        else:
            print(f"    PASS: All {len(png_files)} PNG(s) referenced in Markdown")

    # ═══════════════════════════════════════════════════════════════════
    # Run All
    # ═══════════════════════════════════════════════════════════════════

    def validate(self, docx_path: str = None, check_unused: bool = False):
        """Run all applicable checks."""
        print(f"\nValidating: {self.md_path}")
        print("=" * 60)

        self.check_image_existence()
        if docx_path:
            self.check_docx_embedding(docx_path)
        self.check_chart_density()
        if check_unused:
            self.check_unused_images()

        return self._summarize()

    def _summarize(self):
        """Print summary and return pass/fail."""
        print("\n" + "=" * 60)
        print("VALIDATION SUMMARY")
        print("=" * 60)

        print(f"\nStats:")
        for key, val in self.stats.items():
            print(f"  {key}: {val}")

        n_errors = len([i for i in self.issues if i['severity'] in ('ERROR', 'FAIL')])
        n_warnings = len(self.warnings)

        print(f"\nResults: {n_errors} error(s), {n_warnings} warning(s)")

        if self.issues:
            print("\n  ERRORS (must fix):")
            for i in self.issues:
                print(f"    [{i['category']}] {i['message']}")

        if self.warnings:
            print("\n  WARNINGS (should fix):")
            for w in self.warnings:
                print(f"    [{w['category']}] {w['message']}")

        passed = (n_errors == 0)
        if passed:
            print("\n  ALL CHECKS PASSED!")
        else:
            print(f"\n  {n_errors} error(s) must be fixed before delivery.")

        return passed

    def to_json(self):
        """Export results as JSON."""
        return {
            'file': str(self.md_path),
            'stats': self.stats,
            'issues': self.issues,
            'warnings': self.warnings,
            'passed': len([i for i in self.issues
                           if i['severity'] in ('ERROR', 'FAIL')]) == 0,
        }


# ═══════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description='Validate industry-research report (Markdown + DOCX)')
    parser.add_argument('md_path', help='Path to Markdown report')
    parser.add_argument('--docx', help='Path to DOCX file for embedding check')
    parser.add_argument('--check-unused', action='store_true',
                        help='Also detect unreferenced PNG files')
    parser.add_argument('--json', action='store_true',
                        help='Output results as JSON')
    parser.add_argument('--output', '-o', help='Save JSON report to file')
    args = parser.parse_args()

    validator = ReportValidator(args.md_path)
    passed = validator.validate(
        docx_path=args.docx,
        check_unused=args.check_unused,
    )

    if args.json or args.output:
        result = validator.to_json()
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"\nJSON report saved: {args.output}")
        elif args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))

    sys.exit(0 if passed else 1)


if __name__ == '__main__':
    main()
