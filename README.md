# turkish-postpositions-fa — Turkish postpositions for Persian speakers

A deterministic **Agent Skill** for the part of Turkish grammar that
Persian speakers trip over daily: postpositions. After
[`turkish-nouns-fa`](https://github.com/mohammad-abbasi-sh/turkish-nouns-fa)
(noun cases) and
[`turkish-verbs-fa`](https://github.com/mohammad-abbasi-sh/turkish-verbs-fa)
(conjugation), this is the third pillar — *benim için* vs *bana göre*
vs *benden sonra*, *sabaha kadar* vs *ev kadar*, and the -le/-la
suffix that turns `araba ile` into `arabayla`.

Persian has one word, «برای» / «با» / «تا», where Turkish has a whole
system: every postposition governs a case, the same Persian word maps
to three different Turkish postpositions with three different cases,
and pronouns switch case by group. `turkish-postpositions-fa` makes
every choice **deterministic**: a zero-dependency Python engine plus
a hand-checked A1–B1 table (30 postpositions, 156 nouns, 46 verbs,
full pronoun tables, Persian glosses), with every explanation in
Persian.

No model calls. No downloads. No API keys. Python 3.8+ standard library
only.

## The problem

```
Learner writes:   Ben için geldim.     /  Ev göre bu doğru.
Agent (guessing): looks fine ✓         ← wrong twice, and now the
                                           learner memorizes both errors

With turkish-postpositions-fa:
$ python3 scripts/turkish_postpositions.py check "Ben için geldim."
✗ [TPP-01] «için» با ضمیر حالت مالکیت می‌خواهد: «benim için»، نه «Ben için».
  درستش: Benim için geldim.

$ python3 scripts/turkish_postpositions.py check "Ders sonra geldim."
✗ [TPP-04] «sonra» حالت Ablative می‌خواهد: «dersten sonra»، نه «ders sonra».
  درستش: Dersten sonra geldim.
```

Before/after, from the engine:

| Before (guessed) | After (turkish-postpositions-fa) |
|---|---|
| *Ben için geldim* | *Benim için geldim* — için takes the genitive pronoun |
| *Benim göre bu doğru* | *Bana göre bu doğru* — göre takes the dative pronoun |
| *Ben sonra gel* | *Benden sonra gel* — sonra takes the ablative pronoun |
| *Onların için aldım* | *Onlar için aldım* — onlar is the exception |
| *Eve için geldim* | *Ev için geldim* — için takes a bare noun |
| *Ev göre bu doğru* | *Eve göre bu doğru* — göre takes the dative |
| *Ders sonra geldim* | *Dersten sonra geldim* — sonra takes the ablative |
| *Kitaple yazdım* | *Kitapla yazdım* — back vowel → -la |
| *Arabala gittim* | *Arabayla gittim* — vowel-final → y buffer |
| *Sabah kadar çalıştım* | *Sabaha kadar çalıştım* — kadar-as-until takes the dative |
| *Geldi sonra eve gittim* | *Geldikten sonra eve gittim* — finite verb → -DIktAn |

## What's inside

```
skills/turkish-postpositions-fa/
  SKILL.md                     the agent skill (the contract)
  scripts/turkish_postpositions.py  the engine — lookup, pron, ile, case, check, fix, quiz, anki
  data/postpositions.json      30 postpositions + 156 nouns + 46 verbs + pronouns (hand-checked)
  references/
    postposition-tables.md     the three case groups, pronoun asymmetry, Persian collision map
    persian-traps.md           Persian-interference errors (kadar's two senses, beri/itibaren, dolayı/ötürü/yüzünden)
cursor/turkish-postpositions-fa.mdc  the Cursor rule (same contract, condensed)
mcp-server/                    MCP server (stdio) exposing 9 tools
tests/                         98 tests, all passing (stdlib unittest)
dist/turkish-postpositions-fa-skill.zip  ready-to-upload Claude.ai skill bundle
```

Commands:

```bash
python3 scripts/turkish_postpositions.py lookup göre
python3 scripts/turkish_postpositions.py pron ben sonra   # → benden sonra
python3 scripts/turkish_postpositions.py pron onlar için  # → onlar için (the exception)
python3 scripts/turkish_postpositions.py ile araba         # → arabayla
python3 scripts/turkish_postpositions.py case kitap göre   # → kitaba göre
python3 scripts/turkish_postpositions.py check "Ben için geldim."
python3 scripts/turkish_postpositions.py fix "Ders sonra geldim."
python3 scripts/turkish_postpositions.py quiz --n 5 --level A1 --seed 42
python3 scripts/turkish_postpositions.py anki --kind pronouns --out cards.tsv   # 207 cards
python3 scripts/turkish_postpositions.py anki --out all.tsv   # 1,069 cards
python3 scripts/turkish_postpositions.py list --group abl
```

## Install

**Claude Code** — copy `skills/turkish-postpositions-fa/` into your project's
skills directory (or `~/.claude/skills/` for global use). The skill's
`SKILL.md` frontmatter makes it discoverable; the script path in the
commands is relative to the skill directory.

**Claude.ai** — upload `dist/turkish-postpositions-fa-skill.zip` as a skill (the
zip contains `SKILL.md`, the script, the data and the references).

**Cursor** — copy `cursor/turkish-postpositions-fa.mdc` to `.cursor/rules/` and
`skills/turkish-postpositions-fa/` into your project. Windsurf / Cline /
Continue: see `cursor/README.md`.

**Any MCP client** — point your client at the stdio server:

```json
{
  "mcpServers": {
    "turkish-postpositions-fa": {
      "command": "python3",
      "args": ["/path/to/mcp-server/turkish_postpositions_mcp_server.py"]
    }
  }
}
```

Tools: `lookup_postposition`, `pronoun_form`, `ile_form`, `case_form`,
`check_sentence`, `fix_sentence`, `quiz`, `anki_export`,
`list_postpositions`.

## Why not just another app?

Turkish postposition guides (Turkish Texbook, elon.io, turklogic) and
flashcard decks (Brainscape) are *reference works for learners* — this
is a *tool for agents*: deterministic, scriptable, CI-friendly, with
JSON output, a sentence checker with nine error classes
(TPP-01..TPP-09), quizzes, Anki export and an MCP interface, so a
tutor agent, a content pipeline or a classroom bot can look up, check
and drill without guessing. The 30-postposition dataset is original
and hand-checked, with Persian glosses and the Persian-interference
traps (one Persian word for many Turkish postpositions, kadar's two
senses, the pronoun asymmetry, the onlar exception) that
English-language guides never cover.

## Honest limits

- The list is A1–B1 core vocabulary (v1.0.0) — not a dictionary for
  postpositions outside it; unknown words get a labelled *not in the
  list*, not an answer.
- The sentence checker is deliberately conservative: simple sentences
  with a known noun, pronoun, time word or number before the
  postposition. A possessive reading (`evi için` = for his house), a
  bare adverb (`Sonra gel`), a verb clause (`geldikten sonra`,
  `gelmek için`, `gelmiş gibi`), a measure phrase (`iki saat kadar`,
  `üç gün önce`) and quoted text are left alone rather than guessed.
  No finding ≠ correct.
- `doğru` and `başka` are also adjectives (`Bu doğru.` = this is
  right) — the checker only flags them as postpositions when a verb
  follows.
- `yedi` is both the number seven and the past of `yemek` (ate):
  before sonra/önce the checker lists both readings instead of
  guessing one.
- A deterministic reference, not a teacher: no judgment on style or
  naturalness.

## Nearest neighbors — and the difference

No Turkish postposition agent skill, CLI or MCP server exists today
(checked December 2026). The closest projects solve different problems:

- [timaxmetov/turkish-postpositions](https://github.com/timaxmetov/turkish-postpositions)
  (★0) — a Russian-language learner trainer web app: a study aid for
  humans, no agent skill, no CLI, no MCP, no Persian.
- [oguzhankayan/turkish-native](https://github.com/oguzhankayan/turkish-native)
  (★95) — a translationese skill (Turkish written by natives vs
  translated Turkish): about natural phrasing, with no postposition
  engine, no case tables, no Persian.
- [yucezerey/turkish-anti-ai-skill](https://github.com/yucezerey/turkish-anti-ai-skill)
  (★351) — a humanizer skill (make AI Turkish sound human): about
  style, with no postposition engine and no Persian.

This project is the first deterministic postposition checker for
Persian-speaking learners: a hand-checked case-government table, a
pronoun-case matrix with the onlar exception, a sentence checker with
nine error classes, quizzes, 1,069 Anki cards, a Cursor rule and an
MCP server — all with Persian explanations.

## Roadmap

- Spatial postpositional nouns (`içinde`, `üstünde`, `yanında`,
  `arasında`) — genitive possessor + possessive suffix pattern.
- Person-agreeing forms (`yerime`, `sayende`, `adına`, `açımdan`).
- `nedeniyle` / `sonucunda` / `gereğince` after a verification pass.
- Grow the noun list toward 250 (B2), community contributions welcome
  (schema in `SKILL.md` — verify every combination against a grammar
  reference).
- Spaced-repetition scheduling for `quiz`.

## License

MIT — see LICENSE.
