#!/usr/bin/env python3
"""Convert DOCX to PDF using Microsoft Word COM automation."""
import sys, os
from pathlib import Path

def docx_to_pdf(docx_path: str, pdf_path: str = None):
    if pdf_path is None:
        pdf_path = str(Path(docx_path).with_suffix('.pdf'))
    
    try:
        import win32com.client
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        doc = word.Documents.Open(os.path.abspath(docx_path))
        doc.SaveAs(os.path.abspath(pdf_path), FileFormat=17)
        doc.Close()
        word.Quit()
        print(f"PDF saved: {pdf_path}")
        return True
    except Exception as e:
        print(f"PDF failed for {docx_path}: {e}", file=sys.stderr)
        return False

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python docx_to_pdf.py <file.docx> [output.pdf]")
        sys.exit(1)
    docx_to_pdf(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
