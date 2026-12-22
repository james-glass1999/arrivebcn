"""Daily content-change check for the official pages ArriveBCN depends on.

For each source in sources.yml: download the page, keep only the main text,
compare it with the saved copy in snapshots/, and write a report for every
page that changed. A site that is down is not a change; it is reported only
after 3 failed days in a row.
"""
import difflib, json, re, sys, time
from pathlib import Path

import requests, yaml
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
SNAP = ROOT / "snapshots"
OUT = ROOT / "changes"
FAILS = SNAP / "_failures.json"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
DROP = ["script", "style", "noscript", "nav", "header", "footer", "aside", "form", "iframe", "svg", "button"]
NOISE = [r"cookie", r"^\s*(share|compartir|imprimir|print)\s*$", r"open in a new window", r"^\s*$",
         # "today's date" lines that some sites print on every page (e.g. the police site)
         r"^(lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo|dilluns|dimarts|dimecres|dijous|divendres|dissabte|diumenge|monday|tuesday|wednesday|thursday|friday|saturday|sunday),? \d{1,2}( de)? \w+( de)? \d{4}$",
         # file sizes next to download links, which change when a PDF is re-saved
         r"^\(?(pdf|doc|docx)?,? ?[\d.,]+ ?[kKmM]B\)?$"]
ES = {"de", "la", "el", "los", "las", "para", "con", "por", "del", "una"}
EN = {"the", "and", "of", "to", "for", "with", "your", "you", "is", "are"}


def language(text):
    """Rough guess of a page's main language: 'es', 'en' or '' if unclear."""
    words = re.findall(r"[a-záéíóúñ]+", text.lower())
    es, en = sum(w in ES for w in words), sum(w in EN for w in words)
    if es + en < 20:
        return ""
    return "es" if es > 2 * en else "en" if en > 2 * es else ""


def fetch(url):
    for attempt in range(3):
        try:
            r = requests.get(url, headers={"User-Agent": UA, "Accept-Language": "en,es;q=0.8"}, timeout=45)
            if r.status_code == 200 and r.text:
                return r.text
            err = f"HTTP {r.status_code}"
        except requests.RequestException as e:
            err = type(e).__name__
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(err)


def main_text(html, ignore):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(DROP):
        tag.decompose()
    node = soup.find("main") or soup.find(attrs={"role": "main"}) or soup.find("article") or soup.body or soup
    lines = []
    for raw in node.get_text("\n").splitlines():
        line = re.sub(r"\s+", " ", raw).strip()
        if not line or any(re.search(p, line, re.I) for p in NOISE + ignore):
            continue
        if not lines or lines[-1] != line:
            lines.append(line)
    return "\n".join(lines) + "\n"


def main():
    sources = yaml.safe_load((ROOT / "sources.yml").read_text())
    SNAP.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    fails = json.loads(FAILS.read_text()) if FAILS.exists() else {}
    changed = 0
    for s in sources:
        name, url, guide = s["name"], s["url"], s.get("guide", "")
        if s.get("manual"):
            # Site blocks automated requests: checked by hand once a month (see README)
            print(f"MANUAL {name}: checked by hand monthly; skipped")
            fails.pop(name, None)
            continue
        snap = SNAP / f"{name}.txt"
        try:
            text = main_text(fetch(url), s.get("ignore", []))
        except Exception as e:  # site down or blocking us: not a content change
            fails[name] = fails.get(name, 0) + 1
            print(f"FAIL {name}: {e} ({fails[name]} day(s) in a row)")
            if fails[name] == 3:
                (OUT / f"unreachable-{name}.md").write_text(
                    f"The official page **{name}** could not be downloaded for 3 days in a row ({e}).\n\n"
                    f"- Page: {url}\n- Affects: `{guide}`\n\nOpen it in a browser: it may have moved or been removed.\n")
            continue
        fails.pop(name, None)
        if len(text) < 200:
            print(f"SKIP {name}: page text too short ({len(text)} chars), probably a block page")
            continue
        if not snap.exists():
            snap.write_text(text)
            print(f"BASELINE {name}")
            continue
        old = snap.read_text()
        old_lang, new_lang = language(old), language(text)
        if old_lang and new_lang and old_lang != new_lang:
            # Some sites serve a different language from one day to the next: not a content change
            print(f"LANGUAGE {name}: served in {new_lang}, saved copy is {old_lang}; skipped")
            continue
        if old == text:
            print(f"SAME {name}")
            continue
        diff = list(difflib.unified_diff(old.splitlines(), text.splitlines(), "before", "after", lineterm="", n=1))
        body = "\n".join(diff[:300]) + ("\n… (diff truncated)" if len(diff) > 300 else "")
        (OUT / f"changed-{name}.md").write_text(
            f"The official page **{name}** has changed since the last check.\n\n"
            f"- Page: {url}\n- Affects: `{guide}`\n\n"
            "Lines starting with `-` were removed, lines starting with `+` were added.\n\n"
            f"```diff\n{body}\n```\n\n"
            "**What to do:** if a rule, fee, form, deadline or step changed, update the guide and its "
            "\"Last checked\" date. If it's only wording or layout, close this issue.\n")
        snap.write_text(text)
        changed += 1
        print(f"CHANGED {name}")
    FAILS.write_text(json.dumps(fails, indent=2, sort_keys=True) + "\n")
    print(f"Done: {changed} changed")


if __name__ == "__main__":
    sys.exit(main())
