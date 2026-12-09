import os
import tempfile
import qrcode
from fpdf import FPDF


def _find_cyrillic_font() -> str | None:
    """Finds a system TTF font supporting Cyrillic characters (Linux / Windows / macOS)."""
    candidates = [
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/noto/NotoSans-Regular.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def create_stashes_pdf(
    stashes: list[dict],
    output_path: str = "data/stashes_report.pdf",
    qr_data: str = "https://github.com",
) -> str:
    """Creates a PDF report containing the list of stashes, their statuses, and a QR code."""
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    pdf = FPDF()
    pdf.add_page()

    font_path = _find_cyrillic_font()
    if font_path:
        pdf.add_font("CustomFont", "", font_path)
        pdf.set_font("CustomFont", size=16)
    else:
        pdf.set_font("Helvetica", size=16)

    pdf.cell(0, 10, text="Stash Tracker — Stash List", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    total = len(stashes)
    found_count = sum(1 for s in stashes if s["found"])
    if font_path:
        pdf.set_font("CustomFont", size=11)
    else:
        pdf.set_font("Helvetica", size=11)

    pdf.cell(
        0,
        8,
        text=f"Total: {total} | Found: {found_count} | Remaining: {total - found_count}",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(4)

    if not stashes:
        pdf.cell(0, 8, text="The stash list is empty.", new_x="LMARGIN", new_y="NEXT")
    else:
        for s in stashes:
            status_text = "[FOUND]" if s["found"] else "[NOT FOUND]"
            line = (
                f"#{s['number']} | {s['city']} ({s['x']}, {s['y']}) "
                f"— {s['hint']} — {status_text}"
            )
            pdf.multi_cell(0, 8, text=line, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(8)

    qr_img = qrcode.make(qr_data)
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp_qr:
        tmp_qr_path = tmp_qr.name
        qr_img.save(tmp_qr_path)

    try:
        pdf.cell(0, 8, text="Report QR Code:", new_x="LMARGIN", new_y="NEXT")
        pdf.image(tmp_qr_path, w=40)
    finally:
        if os.path.exists(tmp_qr_path):
            os.remove(tmp_qr_path)

    pdf.output(output_path)
    return output_path