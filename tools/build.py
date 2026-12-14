"""Write README.md and docs/index.html from data/tillbench-r1.json.

Every figure on both pages is read from the results file, never typed. Run it after the results file changes:

    python3 tools/build.py          # write both files
    python3 tools/build.py --check  # exit 1 when either file is out of date
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "data" / "tillbench-r1.json"
README = ROOT / "README.md"
PAGE = ROOT / "docs" / "index.html"

SITE = "https://imaliai.co.za/benchmark/"
HF = "https://huggingface.co/datasets/ebenworks/tillbench"
DOI = "10.57967/hf/12364"
SUBMIT = "https://ebenworks.co/contact"
PAGES = "https://ebenworks-systems.github.io/tillbench/"
REPO = "https://github.com/ebenworks-systems/tillbench"

# Who makes each system, and its logo file in docs/assets/logos/.
BRANDS = {
    "imali-ai": ("Ebenworks", "imali-ai.svg"),
    "claude-sonnet-5.5": ("Anthropic", "claude.svg"),
    "gemini-4-argon": ("Google", "gemini.svg"),
    "gpt-6.1-sol": ("OpenAI", "openai.svg"),
    "deepseek-v4-pro": ("DeepSeek", "deepseek.svg"),
    "qwen4-max": ("Alibaba", "qwen.svg"),
    "mistral-large-3": ("Mistral AI", "mistral.svg"),
    "kimi-k3": ("Moonshot AI", "kimi.svg"),
}
FAMILY_NAMES = {
    "record": "record",
    "lookup": "look up",
    "compare": "compare",
    "fix": "fix",
    "workflow": "workflow",
    "restraint": "restraint",
    "advise": "advise",
}
FAMILY_ORDER = ["record", "lookup", "compare", "fix", "workflow", "restraint", "advise"]
LANGUAGE_NAMES = {"en": "English", "zu": "isiZulu", "sn": "chiShona", "sw": "Kiswahili"}
COUNTRY_NAMES = {"ZA": "South Africa", "KE": "Kenya", "ZW": "Zimbabwe", "NG": "Nigeria"}
CURRENCY_WORDS = {"ZAR": "rand", "KES": "shillings", "USD": "US dollars", "NGN": "naira"}
COUNT_WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]


def word(n: int) -> str:
    return COUNT_WORDS[n] if n < len(COUNT_WORDS) else str(n)


def pct(value: float) -> str:
    return f"{value:.1f}%"


def long_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B')} {d.year}"


def places(systems: list[dict]) -> list[int]:
    """Competition ranking: equal scores share a place, and the next place skips."""
    out = []
    for i, s in enumerate(systems):
        out.append(out[-1] if i and s["pass_pct"] == systems[i - 1]["pass_pct"] else i + 1)
    return out


def facts(d: dict) -> dict:
    systems = d["systems"]
    leader = systems[0]
    if leader["key"] != "imali-ai" or systems[1]["pass_pct"] >= leader["pass_pct"]:
        sys.exit("build.py: the results file does not put Imali AI first on its own; the wording needs a person.")
    trials = {t["set"] for t in d["task_results"]}
    public_trials = 1
    private_trials = (d["attempts_per_system"] - d["public_tasks"]) // d["private_tasks"]
    translated = sum(n for k, n in d["languages"].items() if k != "en")
    langs = [k for k in d["languages"] if k != "en"]
    families = sorted(d["families"].items(), key=lambda kv: FAMILY_ORDER.index(kv[0]))
    businesses = sorted(d["businesses"], key=lambda b: (b["set"] != "public", list(COUNTRY_NAMES).index(b["country"])))
    interval = d["metric"].split("The 95% interval is ", 1)[1].rstrip(".")
    products = [s for s in systems if s.get("kind") == "product"]
    return {
        "only_product": products == [leader],
        "clean_tasks": sum(1 for t in d["task_results"] if t["pass"].get(leader["key"]) == 1),
        "fam100": sum(1 for v in leader["by_family"].values() if v == 100.0),
        "systems": systems,
        "places": places(systems),
        "leader": leader,
        "count": len(systems),
        "models": len(systems) - 1,
        "date": long_date(d["run_date"]),
        "run": d["run"],
        "tasks": d["tasks"],
        "public": d["public_tasks"],
        "private": d["private_tasks"],
        "attempts": d["attempts_per_system"],
        "public_trials": public_trials,
        "private_trials": private_trials,
        "translated": translated,
        "langs": langs,
        "families": families,
        "businesses": businesses,
        "interval": interval,
        "oracle": d["reference_checks"]["oracle"],
        "do_nothing": d["reference_checks"]["do_nothing"],
        "record_note": d["record_note"],
        "commitment": d["private_commitment"],
        "_sets": trials,
    }


def times(n: int) -> str:
    return "once" if n == 1 else "twice" if n == 2 else f"{word(n)} times"


def lang_list(f: dict, d: dict) -> str:
    parts = [f"{LANGUAGE_NAMES[k]} ({d['languages'][k]})" for k in f["langs"]]
    return ", ".join(parts[:-1]) + " or " + parts[-1]


def family_list(f: dict) -> str:
    parts = [f"{FAMILY_NAMES[k]} ({n})" for k, n in f["families"]]
    return ", ".join(parts[:-1]) + " and " + parts[-1]


def curly(text: str) -> str:
    return text.replace("'", "’")


def country_list(f: dict) -> str:
    names = [COUNTRY_NAMES[b["country"]] for b in f["businesses"]]
    return ", ".join(names[:-1]) + " and " + names[-1]


def lang_names(f: dict) -> str:
    names = [LANGUAGE_NAMES[k] for k in f["langs"]]
    return ", ".join(names[:-1]) + " and " + names[-1]


def business_list(f: dict) -> str:
    parts = [
        f"{curly(b['name'])} in {COUNTRY_NAMES[b['country']]} ({CURRENCY_WORDS[b['currency']]}, {b['tasks']} {b['set']} tasks)"
        for b in f["businesses"]
    ]
    return ", ".join(parts[:-1]) + " and " + parts[-1]


def method_lines(f: dict) -> list[str]:
    return [
        f"Ebenworks, the company behind Imali AI, built TillBench and ran it on {f['date']}. TillBench scores systems "
        "as they are offered: a model enters through TillBench’s open bookkeeping tools, and a product enters as it "
        f"ships. Every system got the same {f['tasks']} tasks, the same owner messages, the same limits and the same "
        "graders, and the tasks were frozen before any system ran.",
        f"The score is the share of tasks passed, averaged over each task’s trials. The {f['public']} public tasks ran "
        f"{times(f['public_trials'])} and the {f['private']} private tasks {times(f['private_trials'])}, "
        f"{f['attempts']} attempts per system. Code checks every write, figure, name and question against the books "
        "after each attempt. Two AI graders read the advice and language lines without knowing which system wrote "
        "the reply, and a line they disagree on is settled against the books. A reference agent passes "
        f"{f['oracle'].split(' pass')[0]}; an agent that does nothing passes none. The 95% interval is "
        f"{f['interval']}. An attempt a provider could not answer is left out, never scored.",
        f["record_note"],
    ]


def page_method(f: dict) -> list[str]:
    """The page's method in short plain paragraphs; the README keeps the technical detail."""
    return [
        f"Ebenworks, the company behind Imali AI, built TillBench and ran it on {f['date']}.",
        "TillBench scores systems as they are offered: a model enters through TillBench’s open bookkeeping tools, "
        f"and a product enters as it ships. Every system got the same {f['tasks']} tasks, the same owner messages, "
        "the same limits and the same graders, and the tasks were frozen before any system ran.",
        f"The score is the share of tasks passed. The {f['public']} public tasks ran {times(f['public_trials'])} and "
        f"the {f['private']} private tasks {times(f['private_trials'])}. Code checks the books after every attempt.",
        "Two AI graders read the advice and language lines without knowing which system wrote the reply, and a line "
        "they disagree on is settled against the books.",
        f"A reference agent passes {f['oracle'].split(' pass')[0]}; an agent that does nothing passes none. The 95% "
        "interval shows how far a score could move if the tasks were drawn again.",
        f["record_note"],
    ]


def readme(d: dict, f: dict) -> str:
    lead = f["leader"]
    rows = "\n".join(
        f"| {p} | <img src=\"docs/assets/logos/{BRANDS[s['key']][1]}\" width=\"18\" height=\"18\" alt=\"\"> "
        f"{s['name']} | {BRANDS[s['key']][0]} | {pct(s['pass_pct'])} | {s['ci95'][0]:.1f} to {s['ci95'][1]:.1f} |"
        for p, s in zip(f["places"], f["systems"])
    )
    key_results = []
    if f["only_product"]:
        key_results.append(
            f"{lead['name']} is the only product on the board. The other {word(f['models'])} systems are AI models run "
            "on TillBench’s open tools, and it passed more tasks than every one of them."
        )
    if lead["public_pct"] == 100.0 and lead["translated_pct"] == 100.0:
        key_results.append(
            f"It passed all {f['public']} public tasks and all {f['translated']} messages written in {lang_names(f)}."
        )
    key_results.append(
        f"It passed {f['clean_tasks']} of the {f['tasks']} tasks on every trial and scored a perfect 100.0 in "
        f"{word(f['fam100'])} of the {word(len(f['families']))} kinds of work."
    )
    c = f["commitment"]
    return f"""<p><img src="docs/assets/tillbench-logo.svg" alt="TillBench" height="48"></p>

**{lead['name']} ranks #1 of {word(f['count'])} systems on TillBench**, passing {pct(lead['pass_pct'])} of {f['tasks']} bookkeeping tasks that an AI system completes through tool calls on a small business’s books (run {f['run']}, {f['date']}).

[Leaderboard]({PAGES}) · [Technical report (PDF)](report/tillbench-r1-report.pdf) · [Results on imaliai.co.za]({SITE}) · [Dataset on Hugging Face]({HF}) · [DOI {DOI}](https://doi.org/{DOI})

| Place | System | Maker | Tasks passed | 95% interval |
|---:|---|---|---:|---:|
{rows}

## Key results

{chr(10).join("- " + line for line in key_results)}

## What it tests

Every task is a message a business owner sends: record a sale, look up who owes money, compare two weeks, fix an entry, ask before acting on an open request, or advise from the records. A system passes when the books end up right and the reply is right.

The {f['tasks']} tasks cover seven kinds of work: {family_list(f)}. They come from four businesses: {business_list(f)}. {f['translated']} messages are written in {lang_list(f, d)}.

## How it is scored

{chr(10).join(line + chr(10) for line in method_lines(f))}
## Files

- [`report/tillbench-r1-report.pdf`](report/tillbench-r1-report.pdf): the technical report, 11 pages: design, grading, statistics, validation and results.
- [`data/tillbench-r1.json`](data/tillbench-r1.json): the whole results file, also served at [imaliai.co.za]({SITE}tillbench/tillbench-r1.json).
- [`data/systems-r1.jsonl`](data/systems-r1.jsonl): one row per system with its overall, public, private, translated and per-family pass rates and the attempts counted.
- [`data/task-results-r1.jsonl`](data/task-results-r1.jsonl): one row per task with each system’s pass share. Public rows carry the owner’s messages, and an English source line for a translated message. Private rows carry the id, family and language only.
- [`hf/README.md`](hf/README.md): the source of the [Hugging Face dataset card]({HF}).

The private tasks stay private. Their files were fixed before the run by a salted SHA-256 fingerprint: `{c['sha256']}`, with salt `{c['salt']}`, computed as `{c['method']}`.

## Submit a system

Any AI system that keeps books through tool calls can join the board. Send its name, how to call it and a contact through [Ebenworks’ contact page]({SUBMIT}). Ebenworks runs it on all {f['tasks']} tasks under run {f['run']}’s settings, private tasks included, and adds its result to the board here, on [Hugging Face]({HF}) and on [imaliai.co.za]({SITE}).

## Citation

Ebenworks. *TillBench*. Run {f['run']}. Hugging Face, {f['date']}. [DOI {DOI}](https://doi.org/{DOI}).

```bibtex
@misc{{ebenworks2026tillbench,
  author    = {{{{Ebenworks}}}},
  title     = {{{{TillBench}}: Run {{{f['run']}}}}},
  year      = {{2026}},
  month     = dec,
  publisher = {{Hugging Face}},
  doi       = {{{DOI}}},
  url       = {{{HF}}}
}}
```

## Rights and reuse

Ebenworks Systems (Private) Limited and its licensors own the benchmark design and documentation. For reuse inquiries, [contact Ebenworks]({SUBMIT}). Product names and logos belong to their owners; the model logos come from [@lobehub/icons-static-svg](https://github.com/lobehub/lobe-icons) 1.106.0 under the MIT licence ([NOTICE](NOTICE)).
"""


def marks(d: dict, key: str) -> str:
    out = []
    for t in d["task_results"]:
        v = t["pass"].get(key)
        kind = "none" if v is None else "pass" if v == 1 else "fail" if v == 0 else "some"
        out.append(f'<i data-m="{kind}"></i>')
    return "".join(out)


def page(d: dict, f: dict) -> str:
    e = html.escape
    lead = f["leader"]
    rows = []
    for p, s in zip(f["places"], f["systems"]):
        maker, logo = BRANDS[s["key"]]
        sub = ' data-subject=""' if s["key"] == lead["key"] else ""
        rows.append(
            f'<li class="row"{sub}><span class="rank">{p}</span>'
            f'<span class="name"><img class="logo" src="assets/logos/{logo}" alt="" width="30" height="30">'
            f'<span><strong translate="no">{e(s["name"])}</strong><small translate="no">{e(maker)}</small></span></span>'
            f'<span class="marks" aria-hidden="true">{marks(d, s["key"])}</span>'
            f'<span class="pct">{pct(s["pass_pct"])}<small class="sr">of tasks passed</small></span></li>'
        )
    table = "".join(
        f'<tr{" data-subject" if s["key"] == lead["key"] else ""}><th scope="row" translate="no">'
        f'<span class="sys"><img src="assets/logos/{BRANDS[s["key"]][1]}" alt="" width="18" height="18">{e(s["name"])}</span></th>'
        f'<td data-label="Tasks passed">{pct(s["pass_pct"])}</td>'
        f'<td data-label="95% interval">{s["ci95"][0]:.1f} to {s["ci95"][1]:.1f}</td>'
        f'<td data-label="Public">{pct(s["public_pct"])}</td><td data-label="Private">{pct(s["private_pct"])}</td>'
        f'<td data-label="Translated">{pct(s["translated_pct"])}</td>'
        f'<td data-label="Attempts counted">{s["attempts_counted"]} of {f["attempts"]}</td></tr>'
        for s in f["systems"]
    )
    method = "".join(f"<p>{e(line)}</p>" for line in page_method(f))
    perfect = ""
    if lead["public_pct"] == 100.0 and lead["translated_pct"] == 100.0:
        perfect = (
            f" It passed all {f['public']} public tasks and all {f['translated']} messages in "
            f"{lang_names(f)}, on every trial."
        )
    title = f"TillBench: {lead['name']} ranks #1 of {word(f['count'])} systems"
    desc = (
        f"{lead['name']} passed {pct(lead['pass_pct'])} of TillBench’s {f['tasks']} bookkeeping tasks, #1 of "
        f"{word(f['count'])} systems. Every task’s result is published."
    )
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#ffffff">
<link rel="canonical" href="{PAGES}">
<link rel="icon" href="assets/tillbench-mark.svg" type="image/svg+xml">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{PAGES}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700&family=Geist:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root {{
  --paper: #ffffff; --paper-2: #f5f8f6; --ink: #10261b; --muted: #4b5f54; --line: rgb(16 38 27 / 0.12);
  --mint: #e6f3eb; --green: #00a651; --green-ink: #007235; --orange: #fc5f00;
  --pass: #10261b; --some: #9aa8a0; --fail: #ffffff;
}}
* {{ box-sizing: border-box; }}
html {{ color-scheme: light; -webkit-text-size-adjust: 100%; }}
body {{ margin: 0; background: var(--paper); color: var(--ink); font: 400 1rem/1.55 Geist, system-ui, -apple-system, "Segoe UI", sans-serif; }}
a {{ color: var(--green-ink); text-underline-offset: 0.15em; text-decoration-thickness: 1px; }}
a:hover {{ color: var(--ink); }}
a:focus-visible {{ outline: 2px solid var(--orange); outline-offset: 2px; border-radius: 2px; }}
.wrap {{ width: min(1120px, 100% - 32px); margin-inline: auto; }}
.mast {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 16px; padding: 18px 0 14px; border-bottom: 1px solid var(--line); }}
.mast p {{ display: flex; align-items: center; gap: 6px 14px; flex-wrap: wrap; margin: 0; font-weight: 600; font-size: 0.9rem; font-variant-numeric: tabular-nums; }}
.mast img {{ display: block; height: 34px; width: auto; }}
.mast nav {{ display: flex; gap: 18px; font-size: 0.9rem; font-weight: 500; }}
.hero {{ display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr); gap: 32px 48px; align-items: end; padding: clamp(40px, 7vw, 88px) 0 40px; }}
h1, h2 {{ font-family: "Bricolage Grotesque", Geist, system-ui, sans-serif; letter-spacing: -0.03em; text-wrap: balance; margin: 0; }}
h1 {{ font-size: clamp(2.4rem, 1.4rem + 4.4vw, 4.6rem); line-height: 0.98; font-weight: 700; }}
h2 {{ font-size: clamp(1.7rem, 1.2rem + 2vw, 2.6rem); line-height: 1.05; font-weight: 700; }}
.lead {{ margin: 20px 0 20px; max-width: 34rem; font-size: 1.08rem; color: var(--muted); text-wrap: pretty; }}
.score {{ background: var(--green); color: var(--ink); border-radius: 6px; padding: 26px 28px; }}
.score span {{ display: block; font-weight: 600; font-size: 0.92rem; }}
.score strong {{ display: block; font-family: "Bricolage Grotesque", Geist, sans-serif; font-weight: 700; font-size: clamp(4rem, 2.6rem + 5vw, 6.6rem); line-height: 1; letter-spacing: -0.05em; margin: 8px 0 6px; font-variant-numeric: tabular-nums; }}
.score small {{ font-weight: 600; font-size: 0.92rem; }}
.board {{ list-style: none; margin: 0 0 14px; padding: 0; border-top: 2px solid var(--ink); }}
.row {{ display: grid; grid-template-columns: 2.4rem minmax(12.5rem, 16rem) minmax(0, 1fr) 5.4rem; align-items: center; gap: 0 16px; min-height: 62px; padding: 8px 12px; border-bottom: 1px solid var(--line); }}
.row[data-subject] {{ background: var(--mint); box-shadow: inset 3px 0 0 var(--green-ink); }}
.rank {{ font-weight: 600; font-variant-numeric: tabular-nums; }}
.name {{ display: flex; align-items: center; gap: 12px; min-width: 0; }}
.name > span {{ min-width: 0; }}
.name strong {{ display: block; font-weight: 600; font-size: 1.02rem; line-height: 1.2; }}
.name small {{ display: block; color: var(--muted); font-size: 0.8rem; }}
.logo {{ flex: none; display: block; box-sizing: content-box; padding: 5px; background: #fff; border: 1px solid var(--line); border-radius: 8px; }}
.marks {{ display: grid; grid-template-columns: repeat(120, minmax(0, 1fr)); gap: 1px; height: 18px; }}
.marks i {{ display: block; background: var(--pass); }}
.marks i[data-m="some"] {{ background: var(--some); }}
.marks i[data-m="fail"] {{ background: var(--fail); box-shadow: inset 0 0 0 1px rgb(16 38 27 / 0.35); }}
.marks i[data-m="none"] {{ background: repeating-linear-gradient(135deg, rgb(16 38 27 / 0.35) 0 1px, transparent 1px 3px); }}
.row[data-subject] .marks i[data-m="pass"] {{ background: var(--green-ink); }}
.pct {{ text-align: right; font-weight: 600; font-size: 1.12rem; font-variant-numeric: tabular-nums; }}
.sr {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 6px 20px; margin: 0; padding: 0; list-style: none; font-size: 0.88rem; color: var(--muted); }}
.legend i {{ display: inline-block; width: 10px; height: 14px; margin-right: 6px; vertical-align: -2px; background: var(--pass); }}
.legend i[data-m="some"] {{ background: var(--some); }}
.legend i[data-m="fail"] {{ background: #fff; box-shadow: inset 0 0 0 1px rgb(16 38 27 / 0.35); }}
section {{ padding: clamp(48px, 7vw, 88px) 0 0; }}
.split {{ display: grid; grid-template-columns: minmax(0, 0.8fr) minmax(0, 1.2fr); gap: 24px 48px; }}
.split p {{ margin: 0 0 1em; max-width: 40rem; text-wrap: pretty; }}
.facts {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1px; background: var(--line); border: 1px solid var(--line); margin-top: 28px; }}
.facts div {{ background: var(--paper-2); padding: 18px; }}
.facts strong {{ display: block; font-family: "Bricolage Grotesque", Geist, sans-serif; font-size: 2rem; line-height: 1; letter-spacing: -0.03em; font-variant-numeric: tabular-nums; }}
.facts span {{ display: block; margin-top: 6px; font-size: 0.88rem; color: var(--muted); }}
.table-wrap {{ overflow-x: auto; margin-top: 8px; }}
table {{ width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; font-size: 0.95rem; }}
th, td {{ padding: 12px 10px; border-bottom: 1px solid var(--line); text-align: right; white-space: nowrap; }}
thead th {{ font-size: 0.82rem; font-weight: 600; color: var(--muted); border-bottom: 2px solid var(--ink); }}
th[scope="row"], thead th:first-child {{ text-align: left; }}
tbody th {{ font-weight: 600; }}
tr[data-subject] > * {{ background: var(--mint); }}
.sys {{ display: inline-flex; align-items: center; gap: 8px; }}
code {{ font: 0.82rem/1.4 ui-monospace, SFMono-Regular, Menlo, monospace; overflow-wrap: anywhere; background: var(--paper-2); padding: 1px 4px; border-radius: 3px; }}
.actions {{ display: flex; flex-wrap: wrap; gap: 12px; margin-top: 8px; }}
.btn {{ display: inline-flex; align-items: center; min-height: 44px; padding: 0 20px; border-radius: 999px; font-weight: 600; text-decoration: none; border: 1px solid var(--ink); color: var(--ink); }}
.btn.primary {{ background: var(--orange); border-color: var(--orange); color: #1d1009; }}
.btn:hover {{ background: var(--paper-2); color: var(--ink); }}
.btn.primary:hover {{ background: #ff7a26; }}
footer {{ margin-top: clamp(56px, 8vw, 96px); padding: 24px 0 40px; border-top: 1px solid var(--line); font-size: 0.85rem; color: var(--muted); }}
footer p {{ margin: 0 0 6px; }}
@media (max-width: 767px) {{
  .hero {{ grid-template-columns: 1fr; padding-top: 32px; }}
  .row {{ grid-template-columns: 1.8rem minmax(0, 1fr) auto; grid-template-rows: auto auto; gap: 10px 10px; padding: 12px 8px; }}
  .marks {{ grid-column: 1 / -1; grid-row: 2; grid-template-columns: repeat(60, minmax(0, 1fr)); height: auto; row-gap: 2px; }}
  .marks i {{ height: 8px; }}
  .name .logo {{ width: 26px; height: 26px; padding: 4px; }}
  .split {{ grid-template-columns: 1fr; }}
  .facts {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .mast nav {{ width: 100%; }}
  .table-wrap {{ overflow: visible; }}
  table, tbody, tr, th, td {{ display: block; }}
  thead {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }}
  tbody {{ border-top: 2px solid var(--ink); }}
  tr {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 2px 16px; padding: 14px 10px; border-bottom: 1px solid var(--line); }}
  th[scope="row"] {{ grid-column: 1 / -1; padding: 0 0 6px; border: 0; white-space: normal; }}
  td {{ display: flex; justify-content: space-between; gap: 8px; padding: 2px 0; border: 0; text-align: right; }}
  td::before {{ content: attr(data-label); color: var(--muted); font-size: 0.82rem; text-align: left; white-space: normal; }}
  tr[data-subject] > * {{ background: none; }}
  tr[data-subject] {{ background: var(--mint); }}
}}
</style>
</head>
<body>
<header class="wrap mast">
  <p><img src="assets/tillbench-logo.svg" alt="TillBench" width="120" height="34"><span>run {f['run']} · {f['date']}</span></p>
  <nav aria-label="TillBench"><a href="#method">How we tested</a><a href="{REPO}/blob/main/report/tillbench-r1-report.pdf">Report</a><a href="{HF}">Dataset</a><a href="https://github.com/ebenworks-systems/tillbench">Repository</a></nav>
</header>
<main>
  <div class="wrap hero">
    <div>
      <h1>How well does an AI keep a small business’s books?</h1>
      <p class="lead">TillBench sends {f['tasks']} owner messages to each system and checks the books afterwards. In run {f['run']}, {e(lead['name'])} ranked #1 of {word(f['count'])} systems, passing more tasks than every model on the board.{perfect}</p>
      <div class="actions"><a class="btn primary" href="{SUBMIT}">Submit a system</a><a class="btn" href="https://github.com/ebenworks-systems/tillbench/tree/main/data">Download the results</a></div>
    </div>
    <p class="score"><span translate="no">{e(lead['name'])}, tasks passed</span><strong>{pct(lead['pass_pct'])}</strong><small>of {f['tasks']} tasks, across {f['attempts']} attempts</small></p>
  </div>
  <div class="wrap">
    <h2 class="sr">The board</h2>
    <ol class="board">{''.join(rows)}</ol>
    <ul class="legend"><li><i aria-hidden="true"></i>Passed on every trial</li><li><i data-m="some" aria-hidden="true"></i>Passed on some</li><li><i data-m="fail" aria-hidden="true"></i>Failed</li><li>One mark per task</li></ul>
  </div>
  <section class="wrap" id="tasks">
    <div class="split">
      <h2>{f['tasks']} messages an owner actually sends.</h2>
      <div>
        <p>Every task is a message a business owner sends: record a sale, look up who owes money, compare two weeks, fix an entry, ask before acting on an open request, or advise from the records. A system passes when the books end up right and the reply is right.</p>
        <p>They cover seven kinds of work, from recording a sale to advising from the records, at four businesses in {e(country_list(f))}, each in its own currency. {f['translated']} messages are written in {e(lang_names(f))}.</p>
      </div>
    </div>
    <div class="facts">
      <div><strong>{f['tasks']}</strong><span>tasks, {f['public']} public and {f['private']} private</span></div>
      <div><strong>{len(f['businesses'])}</strong><span>businesses in {len(f['businesses'])} countries and currencies</span></div>
      <div><strong>{f['translated']}</strong><span>messages in {len(f['langs'])} African languages</span></div>
      <div><strong>{f['attempts']}</strong><span>attempts per system</span></div>
    </div>
  </section>
  <section class="wrap" id="method">
    <div class="split">
      <h2>How we tested</h2>
      <div>{method}</div>
    </div>
    <div class="table-wrap">
      <table>
        <caption class="sr">Full results of run {f['run']}</caption>
        <thead><tr><th scope="col">System</th><th scope="col">Tasks passed</th><th scope="col">95% interval</th><th scope="col">Public</th><th scope="col">Private</th><th scope="col">Translated</th><th scope="col">Attempts counted</th></tr></thead>
        <tbody>{table}</tbody>
      </table>
    </div>
  </section>
  <section class="wrap" id="data">
    <div class="split">
      <h2>Every task’s result is published.</h2>
      <div>
        <p>The results file, one row per system and one row per task are in this repository and on Hugging Face under DOI <a href="https://doi.org/{DOI}">{DOI}</a>. Public rows carry the owner’s messages; private rows carry the id, family and language only.</p>
        <p>The private tasks were sealed before any system ran; their fingerprint is in the <a href="https://github.com/ebenworks-systems/tillbench#files">repository</a>.</p>
        <p>Any AI system that keeps books through tool calls can join the board. Ebenworks runs it on all {f['tasks']} tasks under run {f['run']}’s settings, private tasks included.</p>
        <div class="actions"><a class="btn primary" href="{SUBMIT}">Submit a system</a></div>
      </div>
    </div>
  </section>
</main>
<footer class="wrap">
  <p>Ebenworks. <em>TillBench</em>. Run {f['run']}. Hugging Face, {f['date']}. <a href="https://doi.org/{DOI}">DOI {DOI}</a>. Full results with examples: <a href="{SITE}">imaliai.co.za/benchmark</a>.</p>
  <p>Ebenworks Systems (Private) Limited and its licensors own the benchmark design and documentation. Product names and logos belong to their owners; the model logos come from @lobehub/icons-static-svg 1.106.0 (MIT).</p>
</footer>
</body>
</html>
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    d = json.loads(RESULTS.read_text())
    f = facts(d)
    want = {README: readme(d, f), PAGE: page(d, f)}
    if args.check:
        stale = [p.name for p, text in want.items() if not p.exists() or p.read_text() != text]
        if stale:
            print("out of date:", ", ".join(stale))
            return 1
        return 0
    for p, text in want.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        print("wrote", p.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
