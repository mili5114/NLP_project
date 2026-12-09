"""Build the exact 56 x 86 cm portrait PDF requested for course printing."""
from pathlib import Path
import fitz
ROOT = Path(__file__).resolve().parents[2]

CM = 72 / 2.54
W, H = 56 * CM, 86 * CM
source = ROOT / 'report/poster/poster_print_content.pdf'
output = ROOT / 'report/poster/poster_print_56x86.pdf'
if not source.exists():
    raise SystemExit('First render poster_print_content.pdf using build_poster.portrait with reportlab.')
src = fitz.open(source)
doc = fitz.open()
page = doc.new_page(width=W, height=H)
page.draw_rect(page.rect, color=None, fill=(0.953, 0.965, 0.965))
page.show_pdf_page(fitz.Rect(49, 58, W - 49, 2165), src, 0, keep_proportion=True)
page.draw_rect(fitz.Rect(49, 2184, W - 49, 2395), color=None, fill=(1, 1, 1))
page.insert_text((76, 2224), 'What we contributed', fontsize=31, fontname='hebo', color=(0.07, 0.17, 0.22))
lines = [
    'A running CodeAct comparison with the same model, tasks, tools and budgets.',
    'A conservative duplicate-return filter, DEV selection, and a matched C/D ablation.',
    '108 audited EVAL records with per-task logs and paired behavior analysis.',
]
for i, line in enumerate(lines):
    page.insert_text((78, 2267 + 38 * i), line, fontsize=19, fontname='helv', color=(0.07, 0.17, 0.22))
doc.save(output, garbage=4, deflate=True)
print(f'{output}: {W:.2f} x {H:.2f} pt ({W/CM:.1f} x {H/CM:.1f} cm)')
