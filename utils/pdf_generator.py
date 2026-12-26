import re
from fpdf import FPDF

def markdown_to_pdf_bytes(md_text: str, tender_ref: str) -> bytes:
    pdf = FPDF()
    pdf.set_margins(15, 15, 15)
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    w = pdf.epw

    pdf.set_font("Helvetica", "B", 13)
    pdf.multi_cell(w, 8, f"PROCUREGUARD AI - BIS COMPLIANCE & CORRIGENDUM ({tender_ref})")
    pdf.ln(3)

    clean = re.sub(r"[#*`]", "", md_text or "")
    clean = clean.encode("latin-1", "replace").decode("latin-1")

    pdf.set_font("Helvetica", "", 10)
    for line in clean.splitlines():
        s = line.strip()
        if not s:
            pdf.ln(3)
        else:
            s = re.sub(r"(\S{55})", r"\1 ", s)
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(w, 5.5, s)

    return bytes(pdf.output())
