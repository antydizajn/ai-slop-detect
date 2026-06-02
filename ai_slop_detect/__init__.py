"""ai_slop_detect — find LLM-generated text patterns in markdown, code comments, blog posts.

Free CLI. Pattern catalog focused on EN + PL. Built from real production use.
"""
from __future__ import annotations
import re
import sys
import json
import argparse
from pathlib import Path
from collections import Counter
from typing import NamedTuple

__version__ = "0.1.0"


# ---------- AI-tell catalog ----------

# Hard banned phrases — exact match, case-insensitive substring
PHRASE_TELLS_EN = [
    "let me know if",
    "i hope this helps",
    "i hope you find this helpful",
    "as an ai",
    "as a large language model",
    "i don't have personal",
    "i cannot assist with",
    "feel free to ask",
    "in conclusion",
    "in summary",
    "to summarize",
    "in the realm of",
    "it is worth noting",
    "it's important to note",
    "it's worth mentioning",
    "delve into",
    "delving into",
    "navigating the",
    "embark on",
    "embarking on",
    "harness the power",
    "unlock the potential",
    "unleash the potential",
    "transform your workflow",
    "revolutionize",
    "groundbreaking",
    "cutting-edge",
    "state-of-the-art solution",
    "ai-powered",
    "supercharge",
    "tapestry",
    "vibrant",
    "thrives in",
    "moreover,",
    "furthermore,",
    "additionally,",
    "consequently,",
    "however, it's important",
    "pivotal role",
    "in today's fast-paced world",
    "in today's digital landscape",
    "on the other hand,",
    "to put it simply",
]

PHRASE_TELLS_PL = [
    "ponadto",
    "co więcej",
    "w związku z tym",
    "dodatkowo",
    "kluczowym aspektem",
    "warto zauważyć",
    "należy podkreślić",
    "jest to istotne, ponieważ",
    "podsumowując",
    "na koniec chciałabym",
    "mam nadzieję, że ten post",
    "razem zbudujemy",
    "razem osiągniemy",
    "wspólna podróż",
    "rewolucjonizuje",
    "rewolucyjny",
    "rewolucyjna",
    "rewolucyjne",
    "przełomowy",
    "przełomowa",
    "przełomowe",
    "innowacyjny",
    "innowacyjna",
    "innowacyjne",
    "cześć wszystkim",
    "pozdrawiam serdecznie",
    "co o tym myślicie",
    "z pewnością",
    "zdecydowanie",
    "w dobie",
    "u progu",
    "warto pamiętać",
    "kluczowe znaczenie",
    "stanowi to",
    "przyczynia się do",
    "synergia",
    "świat się zmienia",
]

# Character tells: typographic flourishes LLMs love
CHAR_TELLS = {
    "em_dash": "\u2014",       # —
    "en_dash": "\u2013",       # –
    "curly_open_dq": "\u201c", # "
    "curly_close_dq": "\u201d", # "
    "curly_apos": "\u2019",    # '
    "horizontal_ellipsis": "\u2026",  # …
    "non_breaking_space": "\u00a0",
}

# Decorative emoji that scream marketing-AI
DECORATIVE_EMOJI = list("🚀✨💡💪🎉🔥🌟🎊🌈💫⭐🎯💯")

# Sentence openers that LLMs overuse
WEAK_OPENERS = [
    r"\bcertainly[,!.]",
    r"\bof course[,!.]",
    r"\babsolutely[,!.]",
    r"\bgreat (question|point)[,!.]",
    r"\bi'd be happy to",
    r"\bi understand (your|that)",
    r"\bthat's a (great|fantastic|wonderful)",
]


class Hit(NamedTuple):
    line: int
    col: int
    kind: str
    match: str
    line_text: str


def scan_text(text: str) -> list[Hit]:
    """Return all AI-tell hits with line/col positions."""
    hits: list[Hit] = []
    lines = text.splitlines()
    lower_lines = [ln.lower() for ln in lines]

    # Phrase scan (case-insensitive substring)
    for phrase in PHRASE_TELLS_EN + PHRASE_TELLS_PL:
        for i, ln in enumerate(lower_lines, 1):
            start = 0
            while True:
                idx = ln.find(phrase, start)
                if idx < 0:
                    break
                hits.append(Hit(i, idx + 1, "phrase", phrase, lines[i-1]))
                start = idx + len(phrase)

    # Character tells (count once per char per line, list each line)
    for kind, ch in CHAR_TELLS.items():
        for i, ln in enumerate(lines, 1):
            if ch in ln:
                col = ln.index(ch) + 1
                hits.append(Hit(i, col, f"char:{kind}", ch, ln))

    # Decorative emoji
    for i, ln in enumerate(lines, 1):
        for em in DECORATIVE_EMOJI:
            if em in ln:
                col = ln.index(em) + 1
                hits.append(Hit(i, col, "emoji:decorative", em, ln))

    # Weak openers (regex)
    for pat in WEAK_OPENERS:
        rx = re.compile(pat, re.IGNORECASE)
        for i, ln in enumerate(lines, 1):
            m = rx.search(ln)
            if m:
                hits.append(Hit(i, m.start() + 1, "opener", m.group(), ln))

    # Sort by (line, col)
    hits.sort(key=lambda h: (h.line, h.col))
    return hits


def score(text: str, hits: list[Hit]) -> dict:
    """Return summary stats + 0-100 ai_score (higher = more AI-like)."""
    n_chars = len(text)
    n_words = len(text.split())
    n_lines = len(text.splitlines())
    if n_words == 0:
        return {"ai_score": 0, "verdict": "empty", "stats": {}}

    # Density: hits per 100 words
    density = len(hits) / max(n_words / 100.0, 0.01)
    # Distinct kinds reflect breadth of AI-isms (capped)
    kinds = len(set(h.kind for h in hits))

    raw = density * 8 + kinds * 5
    ai_score = min(100, int(raw))

    if ai_score >= 70:
        verdict = "STRONG_AI"
    elif ai_score >= 40:
        verdict = "LIKELY_AI"
    elif ai_score >= 15:
        verdict = "TRACES"
    else:
        verdict = "HUMAN_LIKE"

    by_kind: Counter = Counter(h.kind for h in hits)
    return {
        "ai_score": ai_score,
        "verdict": verdict,
        "stats": {
            "chars": n_chars,
            "words": n_words,
            "lines": n_lines,
            "hits": len(hits),
            "density_per_100w": round(density, 2),
            "by_kind": dict(by_kind),
        },
    }


def fmt_text(path: str, text: str) -> str:
    hits = scan_text(text)
    s = score(text, hits)
    out = []
    out.append(f"== {path} ==")
    out.append(f"verdict: {s['verdict']} (ai_score={s['ai_score']}/100)")
    st = s["stats"]
    out.append(f"stats: {st['hits']} hits across {st['words']} words "
               f"({st['density_per_100w']} per 100w)")
    if s["stats"].get("by_kind"):
        bk = ", ".join(f"{k}={v}" for k, v in sorted(s["stats"]["by_kind"].items()))
        out.append(f"by_kind: {bk}")
    if hits:
        out.append("")
        out.append("hits:")
        for h in hits[:50]:
            preview = h.line_text.strip()
            if len(preview) > 80:
                preview = preview[:77] + "..."
            out.append(f"  {h.line:>4}:{h.col:<3} [{h.kind}] {h.match!r}  | {preview}")
        if len(hits) > 50:
            out.append(f"  ... +{len(hits) - 50} more (use --json to see all)")
    return "\n".join(out)


def fmt_json(path: str, text: str) -> str:
    hits = scan_text(text)
    s = score(text, hits)
    payload = {
        "path": path,
        **s,
        "hits": [
            {"line": h.line, "col": h.col, "kind": h.kind, "match": h.match,
             "line_text": h.line_text}
            for h in hits
        ],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="ai-slop",
        description="Find LLM-generated text patterns. Free, deterministic, no API.",
    )
    p.add_argument("paths", nargs="+", help="Files or directories to scan")
    p.add_argument("--json", action="store_true", help="Emit JSON output")
    p.add_argument("--quiet", action="store_true",
                   help="Only report files with hits (good for CI)")
    p.add_argument("--fail-on", type=int, default=None, metavar="SCORE",
                   help="Exit code 2 if any file scores >= SCORE (CI gate)")
    p.add_argument("--ext", default="md,markdown,mdx,txt,html,rst",
                   help="Comma-separated extensions to scan when given a directory "
                        "(default: md,markdown,mdx,txt,html,rst)")
    p.add_argument("--version", action="version",
                   version=f"ai-slop-detect {__version__}")
    args = p.parse_args(argv)

    exts = {f".{e.strip().lstrip('.').lower()}" for e in args.ext.split(",")}
    files: list[Path] = []
    for raw in args.paths:
        path = Path(raw)
        if path.is_dir():
            for child in path.rglob("*"):
                if child.is_file() and child.suffix.lower() in exts:
                    files.append(child)
        elif path.is_file():
            files.append(path)
        elif raw == "-":
            data = sys.stdin.read()
            if args.json:
                print(fmt_json("<stdin>", data))
            else:
                print(fmt_text("<stdin>", data))
            return 0
        else:
            print(f"warn: skipping {raw} (not a file/dir)", file=sys.stderr)

    if not files:
        print("error: no files matched", file=sys.stderr)
        return 1

    max_score = 0
    for f in sorted(files):
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            print(f"warn: cannot read {f}: {e}", file=sys.stderr)
            continue
        hits = scan_text(text)
        s = score(text, hits)
        max_score = max(max_score, s["ai_score"])

        if args.quiet and not hits:
            continue
        if args.json:
            print(fmt_json(str(f), text))
        else:
            print(fmt_text(str(f), text))
            print()

    if args.fail_on is not None and max_score >= args.fail_on:
        print(f"FAIL: max ai_score={max_score} >= {args.fail_on}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
