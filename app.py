import re, streamlit as st
from pypdf import PdfReader
from agents.pipeline import run_audit_pipeline
from utils.pdf_generator import markdown_to_pdf_bytes

st.set_page_config(page_title="ProcureGuard AI | BIS Compliance Agent", page_icon="🛡️", layout="wide")
st.title("🛡️ ProcureGuard AI: Autonomous BIS Tender Auditor")
st.caption("Multi-Agent Indian Procurement & QCO Verification Engine • Governed by GFR 2017 & BIS Act 2016")

try: sec_key = st.secrets.get("OPENROUTER_API_KEY", "")
except Exception: sec_key = ""

with st.sidebar:
    st.header("⚙️ Agent Control")
    key = sec_key if sec_key else st.text_input("OpenRouter API Key", type="password")
    if sec_key: st.success("API Key: Loaded from Secrets")
    slug = st.selectbox("OpenRouter Router:", ["openrouter/free", "openrouter/auto"], index=0)
    st.divider()
    st.info("**Pipeline:**\n1. Spec Extractor\n2. BIS QCO + Web Tool\n3. GFR 2017 Legal Auditor")

SAMPLES = {
    "PWD School Tender (#PWD/2026/88)": "GOVERNMENT PUBLIC WORKS DEPARTMENT - NOTICE #PWD/2026/88\nIssuing Authority: Chief Engineer, PWD\n1. 500 Nos. - 1200mm Sweep Electric Ceiling Fans, 5-Star. (Standard cited: None)\n2. 2000m - 2.5 sq.mm Single Core PVC Insulated Copper Cable. (Standard cited: IS 694)\n3. 50 MT - High Strength Deformed Steel Bars (Fe 500D). (Standard cited: IS 456)\n4. 300 Nos. - LED Street Light Luminaires, 60W IP66. (Standard cited: None)",
    "Health Dept Medical Tender (#DHS/MED/2026/104)": "DIRECTORATE OF HEALTH SERVICES - TENDER #DHS/MED/2026/104\nIssuing Authority: Central Procurement Cell, DHS\n1. 150 Nos. - Seamless Medical Oxygen Gas Cylinders. (Standard cited: None)\n2. 10,000 Pairs - Sterile Disposable Surgical Rubber Gloves. (Standard cited: IS 4148)\n3. 5 Nos. - Horizontal Cylindrical High-Speed Steam Sterilizer (Autoclave). (Standard cited: None)",
    "Power Grid & Solar Tender (#SPDCL/2026/412)": "STATE POWER DISTRIBUTION COMPANY LTD - TENDER #SPDCL/2026/412\nIssuing Authority: Chief Engineer, SPDCL\n1. 5,000 Nos. - AC Static Watthour Smart Meters. (Standard cited: IS 13779)\n2. 40 Nos. - 100 kVA Oil Immersed Distribution Transformers. (Standard cited: IS 1180)\n3. 500 Nos. - Crystalline Silicon Solar PV Modules, 540Wp. (Standard cited: None)",
}

c1, c2 = st.columns([1, 1.4], gap="large")
with c1:
    st.subheader("📄 1. Tender Ingestion")
    mode = st.radio("Source:", ["Benchmark Samples", "Upload PDF"], horizontal=True)
    txt = st.text_area("Tender Text:", value=SAMPLES[st.selectbox("Select Sample:", list(SAMPLES.keys()))], height=300) if mode == "Benchmark Samples" else ""
    if mode == "Upload PDF":
        up = st.file_uploader("Upload Digital PDF", type=["pdf"])
        if up: txt = "\n".join(p.extract_text() or "" for p in PdfReader(up).pages)
    run = st.button("🚀 Execute Autonomous Audit", type="primary", use_container_width=True)

with c2:
    st.subheader("🤖 2. Telemetry & Compliance Decision")
    if run and key and txt.strip():
        try:
            with st.status("Multi-Agent Pipeline Executing...", expanded=True) as box:
                res = run_audit_pipeline(key, txt, slug, st.write)
                box.update(label="Audit & Corrigendum Ready", state="complete", expanded=False)
            rep, items, ref, auth = res["report_md"], res["items"], res["tender_ref"], res["issuing_authority"]
            u = rep.upper()
            pass_c, miss_c, mis_c = u.count("| PASS |"), u.count("CRITICAL MISSING"), u.count("MISMATCH")
            score = int(round((pass_c / max(len(items), 1)) * 100))

            if score == 100: st.success(f"**Compliance Health Score: {score}%** — Meets all verified BIS QCO mandates.")
            elif score >= 50: st.warning(f"**Compliance Health Score: {score}%** — Moderate Rejection Risk under GFR Rule 144.")
            else: st.error(f"**Compliance Health Score: {score}%** — CRITICAL REJECTION RISK under BIS Act 2016. Corrigendum required.")
            st.progress(score / 100.0)

            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Items Audited", len(items))
            k2.metric("Compliant", pass_c)
            k3.metric("Missing QCO", miss_c)
            k4.metric("Mismatch", mis_c)

            t1, t2, t3, t4 = st.tabs(["📋 Audit & Corrigendum", "✉️ Bidder Email", "🔍 Tool Evidence", "📥 Exports"])
            with t1: st.markdown(rep)
            with t2: st.code(f"Subject: MANDATORY CORRIGENDUM - BIS Update for Tender {ref}\n\nDear Bidders,\n\nPursuant to GFR 2017 (Rule 144) and BIS Act 2016 QCOs, an Official Corrigendum has been issued for Tender {ref} ({auth}). Please attach valid BIS/ISI/CRS licenses with your technical bid.\n\nRegards,\nProcurement Compliance Desk ({auth})", language="text")
            with t3: st.json(items)
            with t4:
                sref = re.sub(r"[^A-Za-z0-9_-]", "_", ref)
                b1, b2 = st.columns(2)
                b1.download_button("📥 Download PDF Notice", markdown_to_pdf_bytes(rep, ref), f"Audit_{sref}.pdf", "application/pdf", use_container_width=True)
                b2.download_button("📄 Download Markdown", rep, f"Audit_{sref}.md", "text/markdown", use_container_width=True)
        except Exception as e: st.error(f"Pipeline Error: {e}")
    elif run: st.error("Provide OpenRouter API Key and valid tender text.")
