import re, streamlit as st
from pypdf import PdfReader
from agents.pipeline import run_audit_pipeline
from utils.pdf_generator import markdown_to_pdf_bytes

st.set_page_config(page_title="ProcureGuard AI | BIS Compliance Agent", page_icon="🛡️", layout="wide")
st.markdown("<style>.kpi{background:#111827;border:1px solid #374151;border-radius:10px;padding:14px;text-align:center}.kn{font-size:28px;font-weight:800}.kl{font-size:12px;color:#9CA3AF;text-transform:uppercase}</style>", unsafe_allow_html=True)
st.title("🛡️ ProcureGuard AI: Autonomous BIS Tender Auditor")
st.caption("Multi-Agent Indian Procurement & BIS Compliance Engine (GFR 2017 & BIS Act 2016)")

try: sec_key = st.secrets.get("OPENROUTER_API_KEY", "")
except Exception: sec_key = ""

with st.sidebar:
    st.header("⚙️ OpenRouter Auto-Router")
    key = sec_key if sec_key else st.text_input("OpenRouter API Key", type="password")
    if sec_key: st.success("Key loaded from Secrets")
    slug = st.selectbox("OpenRouter Model Router:", ["openrouter/free", "openrouter/auto"], index=0)
    st.info("Routes dynamically to any live available OpenRouter model.")

SAMPLES = {
    "PWD School Tender (#PWD/2026/88)": "GOVERNMENT PUBLIC WORKS DEPARTMENT - NOTICE #PWD/2026/88\nIssuing Authority: Chief Engineer, PWD\n1. 500 Nos. - 1200mm Sweep Electric Ceiling Fans, 5-Star. (Standard cited: None)\n2. 2000m - 2.5 sq.mm Single Core PVC Insulated Copper Cable. (Standard cited: IS 694)\n3. 50 MT - High Strength Deformed Steel Bars (Fe 500D). (Standard cited: IS 456)\n4. 300 Nos. - LED Street Light Luminaires, 60W IP66. (Standard cited: None)",
    "Health Dept Medical Tender (#DHS/MED/2026/104)": "DIRECTORATE OF HEALTH SERVICES - TENDER #DHS/MED/2026/104\nIssuing Authority: Central Procurement Cell, DHS\n1. 150 Nos. - Seamless Medical Oxygen Gas Cylinders. (Standard cited: None)\n2. 10,000 Pairs - Sterile Disposable Surgical Rubber Gloves. (Standard cited: IS 4148)\n3. 5 Nos. - Horizontal Cylindrical High-Speed Steam Sterilizer (Autoclave). (Standard cited: None)",
}

c1, c2 = st.columns([1, 1.4], gap="large")
with c1:
    st.subheader("📄 1. Tender Input")
    mode = st.radio("Source:", ["Sample Tender", "Upload PDF"], horizontal=True)
    txt = st.text_area("Tender Text:", value=SAMPLES[st.selectbox("Select Sample:", list(SAMPLES.keys()))], height=300) if mode == "Sample Tender" else ""
    if mode == "Upload PDF":
        up = st.file_uploader("Upload Digital PDF", type=["pdf"])
        if up: txt = "\n".join(p.extract_text() or "" for p in PdfReader(up).pages)
    run = st.button("🚀 Execute Autonomous Audit", type="primary", use_container_width=True)

with c2:
    st.subheader("🤖 2. Telemetry & Audit Output")
    if run and key and txt.strip():
        try:
            with st.status("Executing Multi-Agent Pipeline...", expanded=True) as box:
                res = run_audit_pipeline(key, txt, slug, st.write)
                box.update(label="Audit Complete", state="complete", expanded=False)
            rep, items, ref = res["report_md"], res["items"], res["tender_ref"]
            u = rep.upper()
            k1, k2, k3, k4 = st.columns(4)
            k1.markdown(f'<div class="kpi"><div class="kn" style="color:#60A5FA">{len(items)}</div><div class="kl">Audited</div></div>', unsafe_allow_html=True)
            k2.markdown(f'<div class="kpi"><div class="kn" style="color:#34D399">{u.count("| PASS |")}</div><div class="kl">Passed</div></div>', unsafe_allow_html=True)
            k3.markdown(f'<div class="kpi"><div class="kn" style="color:#F87171">{u.count("CRITICAL MISSING")}</div><div class="kl">Missing</div></div>', unsafe_allow_html=True)
            k4.markdown(f'<div class="kpi"><div class="kn" style="color:#FBBF24">{u.count("MISMATCH")}</div><div class="kl">Mismatch</div></div>', unsafe_allow_html=True)
            t1, t2 = st.tabs(["📋 Audit & Corrigendum", "🔍 Raw Evidence (JSON)"])
            with t1: st.markdown(rep)
            with t2: st.json(items)
            sref = re.sub(r"[^A-Za-z0-9_-]", "_", ref)
            b1, b2 = st.columns(2)
            b1.download_button("📥 Download PDF Notice", markdown_to_pdf_bytes(rep, ref), f"Audit_{sref}.pdf", "application/pdf", use_container_width=True)
            b2.download_button("📄 Download Markdown", rep, f"Audit_{sref}.md", "text/markdown", use_container_width=True)
        except Exception as e: st.error(f"Pipeline Error: {e}")
    elif run: st.error("Provide OpenRouter API Key and valid tender text.")
