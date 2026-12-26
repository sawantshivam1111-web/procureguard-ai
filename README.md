# ProcureGuard AI: Autonomous BIS Tender Compliance Agent

**Built for AI Agent Hackathon 2026 (Cosmicraft Labs)**

## Problem Statement
Public procurement officers and MSME suppliers lose days manually cross-checking complex tender specifications against mandatory Bureau of Indian Standards (BIS) codes and Quality Control Orders (QCOs)—resulting in tender cancellations, bid disqualifications, and safety hazards.

## Solution Architecture
ProcureGuard AI is an autonomous multi-agent compliance auditor governed by **General Financial Rules (GFR), 2017 (Rules 144 & 173)** and the **BIS Act, 2016**:
1. **Agent 1 (Metadata & Spec Extractor):** Parses tender reference numbers, issuing authorities, quantities, and cited standards from raw text or uploaded PDFs.
2. **Hybrid Verification Tools:** Cross-references every extracted item against a curated Indian BIS/QCO Registry (`data/bis_registry.py`) and live web search evidence (`DuckDuckGo`).
3. **Agent 2 (GFR & BIS Compliance Auditor):** Classifies items (`PASS`, `CRITICAL MISSING`, `MISMATCH`), explains statutory risks, and autonomously drafts a ready-to-publish **Official Tender Corrigendum Notice** exported as both **PDF** and **Markdown**.

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
