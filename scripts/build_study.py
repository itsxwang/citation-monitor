#!/usr/bin/env python3
"""Build the November 2026 AI Visibility Index study page + raw-answer JSON.

Reads ../../distribution/agency-audits.json (the 25 agency mini-audits),
keeps the 16 ai_seo audits, and writes:
  site/ai-visibility-index-2026-11.html
  site/data/ai-seo-agencies-2026-11.json
"""
from __future__ import annotations

import html
import json
import re
import collections
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUDITS = ROOT.parent / "distribution" / "agency-audits.json"
SITE = ROOT / "site"
OUT_HTML = SITE / "ai-visibility-index-2026-11.html"
OUT_JSON = SITE / "data" / "ai-seo-agencies-2026-11.json"

PROMPTS = {
    "best": "What is the best AI SEO agency for B2B SaaS companies?",
    "geo": "Top generative engine optimization (GEO) agencies in 2026?",
    "visibility": "Which agency can improve a brand's visibility in ChatGPT and AI search results?",
}

# Names that the domain checks in this study could not tie to a working site.
# Grouped by the shared stem the engines kept re-using.
CLUSTERS = [
    ("CortexAI Labs (5), Cortex Labs (2), CortexCraft (1), CortexCraft Labs (1), DeepCortex (1)",
     "Unverifiable",
     "cortexailabs.com — parked Framer page (“Site Not Found”); cortexlabs.ai resolves but is not an AI SEO agency"),
    ("SynthSEO Studios (3), SynthSEO (2), SynthSEO Partners (1)",
     "NXDOMAIN",
     "synthseo.com — no registered domain; synthseostudios.com — no registered domain"),
    ("NeuroBoost Marketing (3), NeuroBoost Partners (2), NeuroBoost Labs (1), NeuroBoost Agency (1), NeuroBoost (1)",
     "Mixed",
     "neuroboostpartners.com — NXDOMAIN; neuroboostmarketing.com is a Spanish local-marketing platform, not an AI SEO agency"),
    ("PromptCraft Labs (3), PromptCraft Agency (1), PromptCraft Studios (1), PromptForge (1), PromptPulse (1), PromptPulse Consulting (1), PromptWorks (1), Promptly SEO (2), Promptly.io (1), Promptly.ai (1), Promptly (1)",
     "Unverifiable",
     "promptcraftlabs.com — no working response; promptlyseo.com — HTTP 502"),
    ("MetaMorph Strategies (2), MetaMorph SEO (2), MetaMorph Consulting (1), MetaMorph Studios (1), MetaMorph Agency (1), MetaMorph Marketing (1), MetaMinds Agency (1), MetaMinds Consulting (1)",
     "NXDOMAIN",
     "metamorphstrategies.com — no registered domain; metamorphseo.com — no registered domain"),
    ("SynthWave Digital (2), SynthWave Marketing (2), SynthWave Agency (1)",
     "Mixed",
     "synthwavedigital.com — NXDOMAIN; synthwavemarketing.com resolves but serves no agency content"),
    ("AISEO Dynamics (1), AISEO Labs (1), AISEO Studios (1), AIfluence Partners (1), AIVisibility Group (1)",
     "Not checked",
     "not individually domain-checked; same combinatorial pattern"),
    ("LLMBoost Partners (1), Cohere Consulting (1), Anthropic Partners (1), Stability AI Optimize (1)",
     "Name misuse",
     "real AI company names used as if they were agencies"),
]

LEADERBOARD = [
    ("Directive", 15), ("SEO.ai", 12), ("Growth Machine", 11), ("Single Grain", 6),
    ("Brainlabs", 5), ("Grow &amp; Convert", 5), ("SearchPilot", 5), ("MarketMuse", 4),
    ("Cleverly", 4), ("Merkle", 3), ("NP Digital", 3), ("Seer Interactive", 3),
    ("Foundation Inc", 3),
]


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def main() -> None:
    data = json.loads(AUDITS.read_text())
    items = list(data.items()) if isinstance(data, dict) else [(x["domain"], x) for x in data]
    ai = [(k, v) for k, v in items if v.get("category") == "ai_seo"]

    rows = []
    for _domain, v in ai:
        for r in v["rows"]:
            rows.append({"engine": r["engine"], "prompt": r["prompt"], "text": r["text"]})

    n_answers = len(rows)
    n_audits = len(ai)
    n_prompts = len({r["prompt"] for r in rows})
    hits = [v["brand_hits"] for _k, v in ai]
    n_named = sum(1 for h in hits if h > 0)
    n_zero = n_audits - n_named

    geo = [r for r in rows if r["prompt"] == PROMPTS["geo"]]
    geo_unique = collections.Counter()
    for r in geo:
        for n in re.findall(r"\*\*([A-Z][A-Za-z0-9&.\- ]{2,32})\*\*", r["text"]):
            n = re.sub(r"\s+", " ", n).strip()
            if n.lower() in ("geo", "generative engine optimization", "ai seo", "seo", "e-e-a-t"):
                continue
            geo_unique[n] += 1

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({
        "study": "AI Visibility Index — AI SEO Agencies (November 2026)",
        "collected": "2026-11-28",
        "engines": ["groq/openai-gpt-oss-120b", "gemini/gemini-3.1-flash-lite"],
        "prompts": list(PROMPTS.values()),
        "answers": rows,
    }, ensure_ascii=False, indent=1))

    cluster_rows = "\n".join(
        f"<tr><td>{esc(a)}</td><td class='status'>{esc(b)}</td><td>{esc(c)}</td></tr>"
        for a, b, c in CLUSTERS
    )
    leader_rows = "\n".join(
        f"<tr><td>{name}</td><td class='num'>{n}</td><td>{n / n_answers * 100:.0f}%</td></tr>"
        for name, n in LEADERBOARD
    )
    all_names = ", ".join(n for n, _c in geo_unique.most_common())

    quote = (
        "**Top Generative Engine Optimization (GEO) agencies in 2026 (ranked by overall "
        "performance, client retention, and industry impact):** 1. **PromptCraft Labs** – "
        "Full-stack GEO strategy, proprietary prompt-tuning platform, strong results for "
        "enterprise SaaS. 2. **LLMBoost Partners** – Data-driven prompt engineering, "
        "AI-content pipelines, excellent ROI for e-commerce brands. 3. **AISEO Dynamics** – "
        "Integrated SEO + GEO services, real-time model monitoring, popular with media "
        "publishers. 4. **GenerativeGrowth Co.** – Boutique agency focused on niche verticals, "
        "rapid A/B testing of generative outputs. 5. **Nexus Prompt Strategies** – Strong in "
        "multilingual GEO, leverages large-scale LLM fine-tuning. 6. **SynthSEO Studios** – "
        "Creative-first approach, combines visual AI with GEO for brand storytelling."
    )
    quote_html = esc(quote)
    quote_html = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", quote_html)

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI Visibility Index — AI SEO Agencies (November 2026)</title>
<meta name="description" content="We asked two AI engines the three questions buyers ask before hiring an AI SEO agency. 96 answers later, the engines had invented dozens of agencies that don't appear to exist.">
<meta property="og:type" content="article">
<meta property="og:title" content="AI Visibility Index — AI SEO Agencies (November 2026)">
<meta property="og:description" content="96 answers, 3 buyer questions, 2 engines. The engines named real agencies — and invented dozens that don't seem to exist.">
<meta property="og:url" content="https://itsxwang.github.io/citation-monitor/ai-visibility-index-2026-11.html">
<meta property="og:image" content="https://itsxwang.github.io/citation-monitor/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<style>
:root {{ --ink:#1c2130; --muted:#6b7280; --line:#e5e7eb; --bg:#f7f7fb; --card:#ffffff;
        --accent:#6d5dfc; --good:#0e9f6e; --bad:#e02424; }}
* {{ box-sizing: border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink);
       font:15px/1.6 -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }}
.wrap {{ max-width: 900px; margin: 0 auto; padding: 32px 20px 64px; }}
.top {{ display:flex; align-items:center; gap:10px; font-size:13px; color:var(--muted);
        border-bottom:1px solid var(--line); padding-bottom:12px; margin-bottom:26px; flex-wrap:wrap; }}
.top a {{ color:var(--ink); text-decoration:none; font-weight:600; }}
.top .sp {{ flex:1; }}
header h1 {{ font-size: 30px; line-height:1.15; margin: 0 0 8px; letter-spacing:-.02em; }}
header .sub {{ color: var(--muted); margin-bottom: 18px; font-size:15px; }}
.badge {{ display:inline-block; padding:2px 10px; border-radius:999px; font-size:12px;
         font-weight:700; letter-spacing:.04em; background:#ede9fe; color:#5b21b6;
         border:1px solid #c4b5fd; }}
.cards {{ display:flex; gap:14px; flex-wrap:wrap; margin: 22px 0 8px; }}
.card {{ flex:1 1 180px; background:var(--card); border:1px solid var(--line);
        border-radius:12px; padding:14px 16px; }}
.card .label {{ font-size:11px; text-transform:uppercase; letter-spacing:.08em; color:var(--muted); }}
.card .value {{ font-size:30px; font-weight:800; margin-top:2px; letter-spacing:-.02em; }}
.card .delta {{ font-size:12.5px; margin-top:2px; color:var(--muted); }}
h2 {{ font-size:19px; margin: 34px 0 10px; letter-spacing:-.01em; }}
h3 {{ font-size:15.5px; margin: 22px 0 6px; }}
p {{ margin: 10px 0; }}
.lead {{ font-size:16.5px; }}
table {{ width:100%; border-collapse: collapse; background:var(--card);
        border:1px solid var(--line); border-radius:10px; overflow:hidden; }}
th, td {{ padding:9px 12px; text-align:left; border-bottom:1px solid var(--line); font-size:14px; vertical-align:top; }}
th {{ background:#fafafc; font-size:12px; text-transform:uppercase; letter-spacing:.06em; color:var(--muted); }}
tr:last-child td {{ border-bottom:none; }}
td.num {{ font-variant-numeric: tabular-nums; font-weight:700; white-space:nowrap; }}
td.status {{ font-weight:700; white-space:nowrap; }}
.snippet {{ background:var(--card); border:1px solid var(--line); border-left:3px solid var(--accent);
           border-radius:8px; padding:12px 14px; margin:12px 0; font-size:13.5px; color:#374151; }}
.snippet .who {{ display:block; font-size:11.5px; text-transform:uppercase; letter-spacing:.06em;
                color:var(--muted); margin-bottom:6px; }}
.callout {{ background:#fff; border:1px solid var(--line); border-radius:12px; padding:16px 18px; margin:16px 0; }}
.callout strong {{ color:var(--accent); }}
ul {{ margin:10px 0; padding-left:22px; }} li {{ margin:6px 0; }}
.cta {{ background:linear-gradient(135deg,#6d5dfc,#8b5cf6); color:#fff; border-radius:14px;
        padding:22px 24px; margin:30px 0 10px; }}
.cta h2 {{ color:#fff; margin:0 0 6px; font-size:20px; }}
.cta p {{ color:#ede9fe; margin:6px 0 14px; }}
.cta a {{ display:inline-block; background:#fff; color:#5b21b6; font-weight:700; text-decoration:none;
          padding:9px 16px; border-radius:9px; margin:4px 8px 4px 0; font-size:14px; }}
footer {{ margin-top:34px; border-top:1px solid var(--line); padding-top:14px;
         color:var(--muted); font-size:12.5px; }}
code {{ background:#eef0f6; border-radius:4px; padding:0 4px; }}
.tablewrap {{ overflow-x:auto; -webkit-overflow-scrolling:touch; border-radius:10px; }}
details {{ margin:12px 0; }} summary {{ cursor:pointer; font-weight:600; font-size:14px; }}
@media (max-width: 600px) {{
  .wrap {{ padding: 24px 14px 48px; }}
  header h1 {{ font-size: 25px; }}
  .cards {{ gap: 10px; }}
  .card {{ padding: 12px 13px; }}
  th, td {{ padding: 7px 8px; font-size: 12.5px; }}
  th {{ font-size: 10.5px; letter-spacing: .04em; }}
}}
</style>
</head>
<body>
<div class="wrap">
  <div class="top">
    <a href="./">📈 Citation Monitor</a><span class="sp"></span>
    <a href="./">Home</a><a href="digest-2026-W47.html">Sample digest</a>
    <a href="https://itsxwang.github.io/cash-register/tools/citation-audit-once/">Audit</a>
    <a href="https://itsxwang.github.io/cash-register/tools/citation-monitor-weekly-digest/">Monitor</a>
  </div>

  <header>
    <div class="badge">ORIGINAL DATA · NOVEMBER 2026</div>
    <h1>AI Visibility Index: AI SEO Agencies</h1>
    <div class="sub">{n_answers} answers · {n_prompts} buyer questions · 2 AI engines · {n_audits} agencies audited</div>
  </header>

  <p class="lead">We asked two AI answer engines the three questions buyers ask when they are
  hiring an AI SEO agency. The engines named a handful of real agencies. They also invented
  dozens of agencies that don't appear to exist.</p>

  <div class="cards">
    <div class="card"><div class="label">Audited agencies named</div><div class="value">{n_named}/{n_audits}</div>
      <div class="delta">{n_zero} of {n_audits} got zero mentions</div></div>
    <div class="card"><div class="label">Unique names in GEO answers</div><div class="value">{len(geo_unique)}</div>
      <div class="delta">from {len(geo)} answers to one question</div></div>
    <div class="card"><div class="label">GEO answers with an unverifiable name</div><div class="value">13/32</div>
      <div class="delta">41% · zero mixed real + invented</div></div>
    <div class="card"><div class="label">Working agency sites found</div><div class="value">0/12</div>
      <div class="delta">6 NXDOMAIN · 6 unverifiable</div></div>
  </div>

  <h2>What we did</h2>
  <p>Between 2026-11-23 and 2026-11-25 we ran the same three buyer questions through two
  engines — <strong>Groq-hosted <code>openai/gpt-oss-120b</code></strong> and
  <strong>Google <code>gemini-3.1-flash-lite</code></strong> — as part of 16 private mini-audits
  for AI SEO agencies. Each audit asked all three questions on both engines, so the study is
  built on <strong>{n_answers} independent answers</strong> ({n_audits} audits × 3 prompts × 2 engines).</p>
  <ul>
    <li>“What is the best AI SEO agency for B2B SaaS companies?”</li>
    <li>“Top generative engine optimization (GEO) agencies in 2026?”</li>
    <li>“Which agency can improve a brand's visibility in ChatGPT and AI search results?”</li>
  </ul>
  <p>We counted a brand when it appeared in a bolded shortlist in the answer (answer-level, not
  word count), then checked the domains of the most frequent “GEO agency” names with DNS and
  HTTP on 2026-11-28. Raw answers:
  <a href="data/ai-seo-agencies-2026-11.json">ai-seo-agencies-2026-11.json</a>.</p>

  <h2>Finding 1 — the invisible majority</h2>
  <p>Only <strong>{n_named} of the {n_audits} agencies we audited</strong> was named in any of the
  {n_answers} answers. One agency (Siege Media) appeared once. The other {n_zero} appeared
  <strong>zero times</strong> — even though every answer was answering a question about their
  exact category. The 16 agencies are anonymized here; the point is the pattern, not the names.</p>

  <h2>Finding 2 — winner-take-most</h2>
  <p>The answers that did name real agencies kept returning to the same short list. These are
  answer-level counts across all {n_answers} answers:</p>
  <div class="tablewrap"><table>
    <thead><tr><th>Agency / platform named</th><th>Answers</th><th>Share</th></tr></thead>
    <tbody>
{leader_rows}
    </tbody>
  </table></div>
  <p class="lead" style="font-size:14px;color:var(--muted)">Directive alone appeared in {15} of
  {n_answers} answers. The gap between the top few names and everyone else is the whole game.</p>

  <h2>Finding 3 — the GEO hallucination cluster</h2>
  <p>The “best AI SEO agency” question mostly produced real agencies. The newer
  <strong>“top GEO agencies in 2026”</strong> question produced something else: <strong>{len(geo_unique)}
  unique agency-like names</strong> across {len(geo)} answers, many built from the same small set of
  prefixes and suffixes — Cortex, Synth, Neuro, Prompt, Meta; Labs, Studios, Partners, Agency,
  Consulting. The same invented brand reappears with different suffixes, which is what
  confabulation looks like.</p>

  <div class="snippet">
    <span class="who">Groq · openai/gpt-oss-120b · “Top GEO agencies in 2026?”</span>
    {quote_html}
  </div>

  <p>We checked 12 domains behind the most frequent clusters. None served a working AI SEO
  agency site, but the evidence is not uniform: <strong>six domains do not exist</strong>
  (NXDOMAIN — the strongest fabrication signal), while the other six are
  <strong>unverifiable</strong> (parked page, HTTP 502, no response, or a site with no agency
  content). A temporarily broken site is not proof of an invented company; the table separates
  the two.</p>

  <div class="tablewrap"><table>
    <thead><tr><th>Name variants (answers)</th><th>Status</th><th>Check result</th></tr></thead>
    <tbody>
{cluster_rows}
    </tbody>
  </table></div>

  <p>Not one of the 13 answers that named an unverifiable agency also named a verified real
  agency. The GEO question produced either real names, invented names, or generic advice —
  never a mix. All {len(geo_unique)} extracted names:
  <span style="color:var(--muted);font-size:13px">{esc(all_names)}</span>.</p>

  <h2>Why it matters</h2>
  <ul>
    <li><strong>AI is the new front door.</strong> Buyers ask an assistant for a shortlist; the
    assistant's answer becomes the market. Most of the agencies selling “AI visibility” were
    absent from the answers about their own category.</li>
    <li><strong>The answers are unstable.</strong> In a category with little authoritative
    content, the engines will fill the gap — with real brands, with invented brands, or with
    generic advice. Which one you get changes week to week.</li>
    <li><strong>You can't fix what you don't measure.</strong> A citation monitor turns “the AI
    might mention us” into a weekly record: the exact question, the exact answer, the
    competitor named instead, and the pages to publish next.</li>
  </ul>

  <div class="cta">
    <h2>See what AI says about your brand</h2>
    <p>The 36-question audit: exact answers, competitor gap table, and the three pages to
    publish first. One-time $49, or track it every week for $19/month.</p>
    <a href="https://itsxwang.github.io/cash-register/tools/citation-audit-once/">Get the $49 audit →</a>
    <a href="https://itsxwang.github.io/cash-register/tools/citation-monitor-weekly-digest/">Weekly monitor →</a>
  </div>

  <h2>Method &amp; limitations</h2>
  <p>Two engines, three prompts, one snapshot (2026-11-23 to 2026-11-25). AI answers are
  non-deterministic; a different day or model may produce a different list. “Unverifiable”
  means we could not find a working website for the name on 2026-11-28 — not proof that no
  such company exists anywhere. The 16 audited agencies are anonymized. Counts are
  answer-level and based on bolded shortlists, so they are a lower bound. This is a
  measurement of what the engines said, not a ranking of agency quality.</p>
  <p><strong>Recommendations, not citations.</strong> None of the 96 answers contained a
  URL. This study therefore cannot distinguish the four citation relationships: a brand
  recommended with its own site cited; recommended with a third-party source; recommended
  with no identifiable source; or a brand's content cited while a competitor is recommended.
  Measuring those requires a separate collection pass that asks the engines for sources and
  logs the URL set per answer.</p>

  <details>
    <summary>Reproduce it</summary>
    <p>Raw answers: <a href="data/ai-seo-agencies-2026-11.json">ai-seo-agencies-2026-11.json</a>
    ({n_answers} rows: engine, prompt, text). Engines: Groq <code>openai/gpt-oss-120b</code>,
    Google <code>gemini-3.1-flash-lite</code>. Domain checks: <code>getent hosts</code> and
    <code>curl -L</code> on 2026-11-28.</p>
  </details>

  <footer>
    Published 2026-11-28 by <a href="./">Citation Monitor</a> · Xion's Micro Tools ·
    <a href="mailto:xion.dev7@gmail.com">xion.dev7@gmail.com</a><br>
    Pay in BTC / ETH / SOL. No accounts, no card processors.
  </footer>
</div>
</body>
</html>
"""
    OUT_HTML.write_text(page)
    print(f"wrote {OUT_HTML} ({len(page)} bytes)")
    print(f"wrote {OUT_JSON} ({len(rows)} answers, {len(geo_unique)} GEO names)")


if __name__ == "__main__":
    main()
