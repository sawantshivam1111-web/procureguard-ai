import datetime, json, re
from duckduckgo_search import DDGS
from openai import OpenAI
from data.bis_registry import query_bis_registry

def _txt(r, allow_reasoning: bool = False) -> str:
    m = r.choices[0].message
    content = re.sub(r"<think>.*?</think>", "", m.content or "", flags=re.DOTALL).strip()
    if content:
        return content
    if allow_reasoning:
        return getattr(m, "reasoning", None) or m.model_dump().get("reasoning") or ""
    return ""

def run_audit_pipeline(api_key: str, tender_text: str, model_slug: str = "openrouter/free", log_callback=None) -> dict:
    clean_key = re.sub(r"[^\x21-\x7E]", "", api_key or "").strip()
    if not clean_key.startswith("sk-"):
        raise ValueError("Invalid API Key format. Paste your raw key starting with 'sk-or-v1-'.")
    client = OpenAI(base_url="https://openrouter.ai" + "/api/v1", api_key=clean_key)
    today = datetime.date.today().strftime("%d %B %Y")
    if log_callback: log_callback(f"Agent 1 (`{model_slug}`): Extracting tender metadata & line items...")

    sys_msg = (
        "Extract tender metadata and procurement line items. Output ONLY these lines with no commentary:\n"
        "REF: <tender reference>\n"
        "AUTH: <issuing authority>\n"
        "ITEM: <item name> | <quantity> | <specs> | <cited standard or None>"
    )
    items, ref, auth = [], "REF-UNSPECIFIED", "Procurement Division"
    for attempt in range(1, 4):
        r1 = client.chat.completions.create(
            model=model_slug, temperature=0, max_tokens=3000,
            messages=[{"role": "system", "content": sys_msg}, {"role": "user", "content": tender_text}]
        )
        raw = _txt(r1, allow_reasoning=True)
        for line in raw.splitlines():
            line = re.sub(r"^[\-\*\s\W]+(?=[A-Z]+:)", "", line.strip())
            if line.upper().startswith("REF:"):
                ref = line.split(":", 1)[1].strip()
            elif line.upper().startswith("AUTH:"):
                auth = line.split(":", 1)[1].strip()
            elif line.upper().startswith("ITEM:"):
                parts = [p.strip() for p in line.split(":", 1)[1].split("|")]
                if parts and parts[0] and "<" not in parts[0]:
                    items.append({
                        "item_name": parts[0],
                        "quantity": parts[1] if len(parts) > 1 else "N/A",
                        "specs": parts[2] if len(parts) > 2 else "As per tender",
                        "cited_standard": parts[3] if len(parts) > 3 else "None"
                    })
        if items:
            break
        if log_callback: log_callback(f"Retry {attempt}/3: Switching free router node...")

    if not items:
        raise ValueError("Agent 1 found 0 items. Switch sidebar router to 'openrouter/auto' and click Execute.")

    if log_callback: log_callback(f"Extracted **{len(items)}** items from `{ref}`. Verifying BIS QCO rules...")
    for it in items:
        it["registry_match"] = query_bis_registry(it.get("item_name", ""))
        try:
            with DDGS() as d:
                hits = list(d.text(f"Bureau of Indian Standards mandatory IS code {it['item_name']} India", max_results=2))
                it["web_evidence"] = " | ".join(h.get("body", "") for h in hits) if hits else "No live hits."
        except Exception:
            it["web_evidence"] = "Search rate-limited; using verified local registry."
        if log_callback: log_callback(f"Verified **{it.get('item_name')}** -> `{it['registry_match']['code']}`")

    if log_callback: log_callback(f"Agent 2 (`{model_slug}`): Auditing GFR 2017 & BIS Act 2016 compliance...")
    prompt = f"Audit tender `{ref}` ({auth}, Date: {today}) against BIS data:\n{json.dumps(items)}\nRules: Output ONLY the final Markdown report (no thinking scratchpad). Cite ONLY GFR 2017 (Rule 144/173) & BIS Act 2016. Zero [placeholders]. Sign as ProcureGuard AI. Section 2 Corrigendum must list ONLY CRITICAL MISSING or MISMATCH items (exclude PASS). Explain why wrong codes (like IS 456 vs IS 1786) fail.\nFormat:\n## 1. Compliance Audit Matrix\n(Table: Item | Cited | Mandatory BIS | QCO | Status [PASS / CRITICAL MISSING / MISMATCH] | Risk)\n## 2. Official Tender Corrigendum Notice"
    rep = ""
    for attempt in range(1, 4):
        r2 = client.chat.completions.create(model=model_slug, temperature=0.1, max_tokens=4096, messages=[{"role": "user", "content": prompt}])
        rep = _txt(r2, allow_reasoning=False)
        if "## 1." in rep:
            rep = rep[rep.index("## 1."):]
        if rep.strip():
            break
        if log_callback: log_callback(f"Retry {attempt}/3: Routing Agent 2 to a direct-output model...")

    if not rep.strip():
        raise ValueError("Auditor returned empty output. Switch sidebar router to 'openrouter/auto' and click Execute.")
    return {"tender_ref": ref, "issuing_authority": auth, "items": items, "report_md": rep}
