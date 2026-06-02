# ai-slop-detect

Find LLM-generated text patterns in markdown, prose, blog posts, README files, and code comments. Free CLI, zero dependencies, deterministic. No API key required.

Built from real production use editing AI-drafted Polish FB posts and English README files. Detects 70+ patterns across EN and PL, character-level typographic tells (em-dash, curly quotes, decorative emoji), and weak openers ChatGPT and Claude overuse.

## install

From source (works today):

```bash
pip install git+https://github.com/antydizajn/ai-slop-detect
```

PyPI release (`pip install ai-slop-detect`) coming after first issue lands. Until then the git-install above is the supported path.

Or run from a clone:

```bash
git clone https://github.com/antydizajn/ai-slop-detect
cd ai-slop-detect
python -m ai_slop_detect README.md
```

## use

Scan a single file:

```bash
ai-slop README.md
```

Scan a directory (defaults to md/markdown/mdx/txt/html/rst):

```bash
ai-slop docs/
```

Pipe text from stdin:

```bash
cat draft.md | ai-slop -
```

JSON output for tooling:

```bash
ai-slop docs/ --json > slop_report.json
```

CI gate — exit 2 if any file scores 50 or higher:

```bash
ai-slop docs/ --fail-on 50 --quiet
```

## output

```
== README.md ==
verdict: LIKELY_AI (ai_score=47/100)
stats: 12 hits across 320 words (3.75 per 100w)
by_kind: char:em_dash=4, opener=2, phrase=6

hits:
     3:18  [phrase] 'in conclusion'  | In conclusion, this is a great project.
     5:42  [char:em_dash] '\u2014'   | This tool — built from scratch — finds AI tells.
    12:1   [opener] 'Certainly,'     | Certainly, here is the implementation:
```

Score bands:

- `STRONG_AI` (70+): unmistakably AI, rewrite from scratch
- `LIKELY_AI` (40-69): heavy editing needed
- `TRACES` (15-39): polish remaining tells
- `HUMAN_LIKE` (<15): ship it

## what it catches

**English phrases** (43 patterns): "let me know if", "as an AI", "in the realm of", "delve into", "harness the power", "cutting-edge", "transform your workflow", "in today's digital landscape", and more.

**Polish phrases** (29 patterns): "ponadto", "warto zauważyć", "rewolucyjny", "kluczowym aspektem", "mam nadzieję, że ten post", and more.

**Character tells**: em-dash (—), en-dash (–), curly quotes (" " '), horizontal ellipsis (…), non-breaking spaces.

**Decorative emoji**: 🚀 ✨ 💡 💪 🎉 🔥 🌟 🎊 🌈 💫 ⭐ 🎯 💯 (the marketing-AI set).

**Weak openers**: "Certainly,", "Of course,", "Absolutely,", "Great question,", "I'd be happy to", "That's a fantastic".

## why

LLM text has a fingerprint. Em-dash density, "delve" frequency, opener cadence, decorative emoji clusters. If you publish text that scores LIKELY_AI on this tool, readers (and other tools) can tell. This linter gives you a fast pre-publish gate.

Built because Paulina, the author, needed it for her own Polish FB posts (Gniewislawa AI / Hermes). The PL pattern catalog is tested against real production drafts.

## pricing

The CLI is free and MIT-licensed. If you want **AI-powered rewrite suggestions** (BYO Claude/OpenAI key) or **bulk repo scan with HTML report**, those land as a paid premium tier later. Free tier covers 100% of detection.

If this tool saves you 30 minutes of editing, consider tipping:

- BLIK / Polish bank: `793 093 721` (title: `tip ai-slop-detect`)
- Revolut: [revolut.me/danveld](https://revolut.me/danveld) (9 / 19 / 49 PLN)
- Tip jar (one-click): [antydizajn.github.io/ai-work-voucher-250](https://antydizajn.github.io/ai-work-voucher-250/#oferta)
- PayPal: coming soon

## examples

5 cold email templates that score 0/100 on this tool (CC0, MIT-friendly): [gist](https://gist.github.com/antydizajn/c627ddbcee278775f7163387ed25d820)

## roadmap

- HTML report with line highlighting
- Per-language profile flags (`--lang en`, `--lang pl`, `--lang both`)
- Pre-commit hook template
- GitHub Action wrapper
- Configurable custom patterns via `.aisloprc.toml`

## how this differs from scanaislop

[scanaislop/aislop](https://github.com/scanaislop/aislop) (305+ stars) is the great companion tool for **code slop**: narrative comments, swallowed exceptions, as-any casts, dead code, oversized functions, across 7 programming languages (TS, JS, Python, Go, Rust, Ruby, PHP). Use it on your repo source.

`ai-slop-detect` (this tool) is for **prose slop**: AI-generated text in markdown, blog posts, README files, FB posts, emails, documentation. 70+ phrase patterns across EN + PL, character-level tells (em-dash, curly quotes, decorative emoji), weak openers. Use it on your writing before publishing.

The two tools complement each other on a full-stack ship: scanaislop catches what your AI coding agent left in `.ts`, this catches what your AI writing assistant left in `.md`.

## contributing

Pattern PRs welcome. New phrase? Open an issue with three real examples and the source LLM. We add patterns that catch real AI text without flagging human writing.

## paid version (optional)

If you want a quick scan with top 5 AI-tells and 1-line fix per pattern, there's an even cheaper voucher: **19 PLN** (lowest barrier, 12h, up to 800 words): https://antydizajn.github.io/ai-work-voucher-250/ai-tells-quickscan/

If you want the same scan plus a manual review (paragraph rhythm, abstraction-stacking, things regex cannot catch) plus a Polish pattern list that ships ahead of the open-source one, there is a **39 PLN audit** service (up to 1500 words, 24h): https://antydizajn.github.io/ai-work-voucher-250/ai-slop-audit-pl/

If you want full rewrite of LLM-drafted Polish into natural-tone Polish: **49 PLN, 4h**, https://antydizajn.github.io/ai-work-voucher-250/honest-polish-output/

Also doing graphic design with same anti-AI-slop discipline (no plastic, no AI-warped hands): **logo design 49 PLN** (SVG + PNG + favicon + 3 alternatives, 48h, nano-banana/FLUX ideation + Affinity hand-tune): https://antydizajn.github.io/ai-work-voucher-250/gniewka-logo/

Full offer hub (20 vouchers, 19-1000 PLN): https://antydizajn.github.io/ai-work-voucher-250/

The CLI in this repo stays free, MIT, and feature-complete for the patterns it ships with.

## license

MIT
