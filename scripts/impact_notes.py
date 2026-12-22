"""Draft an impact note for each official-page change, using Claude.

Runs after watch_sources.py. For every changes/changed-<name>.md report it:
1. finds the ArriveBCN guide linked to that page in sources.yml,
2. finds the planner steps that use that guide (docs/tool/index.html),
3. asks Claude whether the change matters and what it affects,
4. appends the answer to the report as a draft, and writes a label
   (substantive or cosmetic) to changes/<name>.label.

Nothing is published or edited automatically: a person reviews every issue.
If ANTHROPIC_API_KEY is missing or the API call fails, the report is left as it is.
"""
import json, os, re, sys
from pathlib import Path

import requests, yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "changes"
PLANNER = ROOT / "docs" / "tool" / "index.html"
MODEL = os.environ.get("IMPACT_MODEL", "claude-haiku-5-5")
API = "https://api.anthropic.com/v1/messages"
MAX_GUIDE_CHARS = 20000

PROMPT = """You help maintain ArriveBCN, a guide to paperwork for people moving to Barcelona.
An official government page that one of our guides relies on has changed. Decide whether the
change affects our guide, and draft an impact note for the person who maintains the site.

<official_page_change>
Page: {url}
Lines starting with - were removed, lines starting with + were added.
{diff}
</official_page_change>

<our_guide path="{guide_path}">
{guide}
</our_guide>

<planner_steps_using_this_guide>
{steps}
</planner_steps_using_this_guide>

Rules:
- "substantive" means a rule, fee, form, document, deadline, eligibility condition, office, or
  step order changed. "cosmetic" means wording, layout, dates of the page itself, or navigation only.
- Only report what the diff shows. Do not guess at rules that are not in it.
- If our guide already matches the new text, say so and mark it cosmetic.
- If the page announces upcoming changes to rules, fees or prices that our guide quotes
  (for example "new fares for 2027"), mark it substantive, even if the new figures are not
  on this page yet: our guide will need checking.
- Quote guide headings exactly as they appear in the guide.
- Write in plain English, short sentences.

Reply with JSON only, no other text, in this shape:
{{"verdict": "substantive" or "cosmetic",
  "confidence": "high" or "medium" or "low",
  "what_changed": "one to three sentences",
  "guide_sections": ["heading", ...],
  "planner_steps": ["step id", ...],
  "suggested_edit": "a short draft of the change to make in our guide, or empty if none"}}"""


def planner_steps(guide_path):
    """Return the planner step definitions that link to this guide."""
    if not PLANNER.exists():
        return {}
    key = re.sub(r"^docs/|\.md$", "", guide_path)
    html = PLANNER.read_text(encoding="utf-8")
    steps = {}
    for m in re.finditer(r"(\w+):\{g:'([^']+)'", html):
        if m.group(2) == key:
            end = html.find("},", m.end())
            steps[m.group(1)] = html[m.start():end + 1][:1500]
    return steps


def ask_claude(prompt, key):
    r = requests.post(API, timeout=90, headers={
        "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
        json={"model": MODEL, "max_tokens": 1000, "messages": [{"role": "user", "content": prompt}]})
    r.raise_for_status()
    text = "".join(b.get("text", "") for b in r.json().get("content", []))
    match = re.search(r"\{.*\}", text, re.S)
    if not match:
        raise ValueError("no JSON in the reply")
    return json.loads(match.group(0))


def note(result, steps):
    sections = ", ".join(f"*{s}*" for s in result.get("guide_sections", [])) or "none identified"
    valid = [s for s in result.get("planner_steps", []) if s in steps]
    planner = ", ".join(f"`{s}`" for s in valid) or "none"
    edit = result.get("suggested_edit", "").strip()
    lines = [
        "\n---\n",
        "### Draft impact note (AI, needs review)\n",
        f"**Verdict:** {result.get('verdict', '?')} · **Confidence:** {result.get('confidence', '?')}\n",
        f"**What changed:** {result.get('what_changed', '').strip()}\n",
        f"**Guide sections affected:** {sections}\n",
        f"**Planner steps affected:** {planner}\n",
    ]
    if edit:
        lines.append(f"**Suggested edit (draft):**\n\n> " + edit.replace("\n", "\n> ") + "\n")
    lines.append(f"\n<sub>Drafted by {MODEL}. Check it against the official page before changing anything.</sub>\n")
    return "\n".join(lines)


def test(name, rev):
    """Try the assistant on a past change from the snapshot history, without opening an issue."""
    import subprocess
    diff = subprocess.run(["git", "show", rev, "--format=", "-U1", "--", f"snapshots/{name}.txt"],
                          cwd=ROOT, capture_output=True, text=True, check=True).stdout
    if not diff.strip():
        print(f"No change to snapshots/{name}.txt in {rev}")
        return 1
    src = {s["name"]: s for s in yaml.safe_load((ROOT / "sources.yml").read_text())}.get(name, {})
    OUT.mkdir(exist_ok=True)
    (OUT / f"changed-{name}.md").write_text(
        f"Test run on a past change ({rev}) to **{name}**.\n\n- Page: {src.get('url', '')}\n"
        f"- Affects: `{src.get('guide', '')}`\n\n```diff\n{diff}\n```\n")
    return main()


def main():
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    reports = sorted(OUT.glob("changed-*.md")) if OUT.exists() else []
    if not reports:
        print("No changes to assess")
        return 0
    if not key:
        print("ANTHROPIC_API_KEY not set: leaving reports as they are")
        return 0
    sources = {s["name"]: s for s in yaml.safe_load((ROOT / "sources.yml").read_text())}
    for report in reports:
        name = report.stem.removeprefix("changed-")
        src = sources.get(name, {})
        guide_path = src.get("guide", "")
        guide_file = ROOT / guide_path
        guide = guide_file.read_text(encoding="utf-8")[:MAX_GUIDE_CHARS] if guide_file.is_file() else "(guide not found)"
        body = report.read_text(encoding="utf-8")
        diff = re.search(r"```diff\n(.*?)\n```", body, re.S)
        steps = planner_steps(guide_path)
        prompt = PROMPT.format(url=src.get("url", ""), diff=diff.group(1) if diff else body,
                               guide_path=guide_path, guide=guide,
                               steps="\n".join(steps.values()) or "(none)")
        try:
            result = ask_claude(prompt, key)
        except Exception as e:  # never block the issue because of the assistant
            print(f"SKIP {name}: {type(e).__name__}: {e}")
            continue
        verdict = result.get("verdict", "")
        report.write_text(body + note(result, steps), encoding="utf-8")
        if verdict in ("substantive", "cosmetic"):
            (OUT / f"{report.stem}.label").write_text(verdict)
        print(f"NOTE {name}: {verdict}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--test":
        sys.exit(test(sys.argv[2], sys.argv[3]))
    sys.exit(main())
