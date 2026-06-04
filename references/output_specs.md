# Output Specs

The user must choose one output format: PDF, DOCX, or PPTX.

## PDF

Use PDF for board-ready or external-facing reports.

- Embed charts as PNG images.
- Use red headings and red accent rules.
- Include page numbers.
- Keep source notes legible.
- Ensure Chinese text renders with a CJK-capable font.

## DOCX

Use DOCX when the report needs editing or review.

- Use Word heading styles mapped to red H1/H2 styling.
- Insert charts inline after the relevant paragraph.
- Use clean tables with light red header fills.
- Include source notes as captions or small gray paragraphs.

## PPTX

Use PPTX for executive presentation.

- Build editable slides.
- Use 16:9 layout.
- Recommended slide flow:
  1. Cover.
  2. Executive conclusion.
  3. Market size and why now.
  4. Segments or customer insight.
  5. Competition or company landscape.
  6. Economics, value chain, or financing.
  7. Risks.
  8. Recommendations.
  9. Closing / decision questions.
- Do not use the old generated-image PPT style.
- Insert charts as PNGs while keeping titles, bullets, tables, and notes editable.

## Format Fallback

If local tooling cannot directly produce the requested binary format, create the closest editable source artifact and clearly state what prevented binary packaging. Do not switch output format without user approval.

