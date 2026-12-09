---
name: turkish-postpositions-fa
description: Turkish postpositions for Persian speakers — look up which case a postposition governs (için/gibi/kadar take nominative, göre/rağmen/karşı/doğru take dative, sonra/önce/beri take ablative), get the correct pronoun form (benim için, bana göre, benden sonra), use the -le/-la suffix correctly, and check a learner's Turkish sentence for postposition errors, with a deterministic zero-dependency tool. Use when writing or correcting Turkish for Persian-speaking learners, when an agent must not guess a postposition or a case, or when building Turkish-learning features. Never guess a postposition — look it up.
---

# Turkish postpositions for Persian speakers — look it up, never guess it

Persian has one word, «برای» / «با» / «تا», where Turkish has a whole
system: every postposition governs a case, the same Persian word maps
to three different Turkish postpositions with three different cases
(«تا» = `kadar` for comparison, `kadar` + dative for "until",
`dek`/`değin` in formal writing), and pronouns switch case by group
— `benim için` but `bana göre` but `benden sonra`. Agents answering
from memory get these wrong constantly — `ben için`, `eve göre`,
`ders sonra`, `kitaple` — and a wrong form memorized once is hard to
unlearn. This skill makes postpositions **deterministic**: a
zero-dependency engine plus a hand-checked A1–B1 table
(30 postpositions, 156 nouns, 46 verbs, full pronoun tables, Persian
glosses), with every explanation in Persian.

## The contract

1. **Never guess a postposition.** When Turkish text is on the table,
   run the bundled tool (pure stdlib, no downloads, no API):

   ```bash
   python3 scripts/turkish_postpositions.py lookup göre [--json]
   python3 scripts/turkish_postpositions.py pron ben sonra [--json]
   python3 scripts/turkish_postpositions.py ile araba [--json]
   python3 scripts/turkish_postpositions.py case kitap göre [--json]
   ```

   `lookup` prints the case a postposition governs, its Persian
   meaning, an example, and the correct pronoun forms. `pron`
   prints the correct pronoun form before a postposition
   (`ben sonra` → `benden sonra`). `ile` prints the attached
   -le/-la form of a word (`araba` → `arabayla`). `case` prints the
   correct complement form (`kitap göre` → `kitaba göre`).
   Exit codes: `0` = found · `1` = not in the list ·
   `2` = usage error.

2. **Check learner sentences conservatively.** The checker only flags
   what it can decide — nine error classes, each with an ID:

   ```bash
   python3 scripts/turkish_postpositions.py check "Ben için geldim" [--json]
   # → [TPP-01] «için» با ضمیر حالت مالکیت می‌خواهد: «benim için»، نه «Ben için».
   #   درستش: Benim için geldim.
   ```

   | ID | What it catches | Example |
   |---|---|---|
   | TPP-01 | wrong pronoun case before a postposition | `ben için` → `benim için`, `benim göre` → `bana göre`, `onların için` → `onlar için` |
   | TPP-02 | wrong noun case before a nominative postposition | `eve için` → `ev için` |
   | TPP-03 | wrong noun case before a dative postposition | `ev göre` → `eve göre` |
   | TPP-04 | wrong noun case before an ablative postposition | `ders sonra` → `dersten sonra` |
   | TPP-05 | ile suffix: wrong harmony or missing buffer y | `kitaple` → `kitapla`, `arabala` → `arabayla`, `benle` → `benimle` |
   | TPP-06 | kadar as "until" without its dative | `sabah kadar` → `sabaha kadar` |
   | TPP-07 | wrong noun case before a possessive-type postposition | `eve hakkında` → `ev hakkında` |
   | TPP-08 | kadar with a wrong case (two senses, no auto-fix) | `evden kadar` → `ev kadar` / `eve kadar` |
   | TPP-09 | finite verb before sonra/önce | `geldi sonra` → `geldikten sonra`, `geldi önce` → `gelmeden önce` |

   `fix` applies the corrections and re-checks (`fix` stops at an
   ambiguous fix and lists the options instead of guessing).
   Exit codes: `0` = no findings · `1` = findings · `2` = usage error.
   **No finding is not a proof of correctness** — say that when
   reporting. The checker is deliberately conservative: unknown words
   are never flagged, a possessive reading (`evi için` = for his
   house) is left alone, bare adverbs (`Sonra gel`), verb clauses
   (`geldikten sonra`, `gelmeden önce`, `gelmek için`,
   `gelmiş gibi`), measure phrases (`iki saat kadar`,
   `üç gün önce`) and quoted text are left alone rather than guessed;
   `su` is special only for vowel-initial suffixes (`suyu`, `suya`)
   — its ile-form is the regular `suyla`.

3. **Drill and export.** `quiz [--n 5] [--level A1] [--seed N]
   [--answers a,b,c]` runs an interactive drill (seeded sets are
   reproducible); `anki [--level A1]
   [--kind postpositions|pronouns|nouns|ile|time|verbs|all]
   [--out cards.tsv]` exports the lists as Anki-importable TSV
   (1,069 cards in total).

## The three groups — and the pronoun asymmetry

| Group | Case | Postpositions | Pronoun |
|---|---|---|---|
| Nominative | bare noun | için, gibi, kadar (comparison), ile, hakkında, yüzünden, tarafından, boyunca, vasıtasıyla, itibarıyla, bakımından, amacıyla, sırasında, esnasında | genitive: benim için, senin gibi — **except onlar: onlar için** |
| Dative | -(y)A | göre, rağmen, karşı, karşın, doğru, dair, dek, değin, kadar (until) | dative: bana göre, sana rağmen |
| Ablative | -DAn | sonra, önce, beri, itibaren, başka, dolayı, ötürü, yana | ablative: benden sonra, senden önce |

`kadar` is two postpositions in one word: comparison takes a bare
noun (`ev kadar`, `benim kadar`), "until" takes the dative
(`eve kadar`, `sabaha kadar`, `saat beşe kadar`). After a number +
time unit it means "about" and takes no case (`iki saat kadar`).

## Know the limits — and say them

- The curated list is A1–B1 core vocabulary (30 postpositions, v1.0.0).
  It does not replace a dictionary for postpositions outside it —
  the spatial postpositional nouns (`içinde`, `üstünde`, `yanında`,
  `arasında`) and the person-agreeing forms (`yerime`, `sayende`,
  `adına`, `açımdan`) are documented in
  `references/persian-traps.md` but not in the checker.
- The sentence checker handles simple sentences with a known noun,
  pronoun, time word or number before the postposition. Complex
  sentences are left alone rather than guessed.
- `doğru` and `başka` are also adjectives (`Bu doğru.` = this is
  right) — the checker only flags them as postpositions when a verb
  follows (`Bu doğru yürü.` → `Buna doğru yürü.`).
- `yedi` is both the number seven and the past of `yemek` (ate):
  before sonra/önce the checker lists both readings instead of
  guessing one.
- This is a deterministic reference, not a teacher: it cannot judge
  style, word choice or whether a sentence sounds natural.

## Layout

- `scripts/turkish_postpositions.py` — the engine (lookup, pron, ile,
  case, check, fix, quiz, anki). Loads `data/postpositions.json`
  relative to itself.
- `data/postpositions.json` — the hand-checked tables. Contributions
  welcome: keep the schema (`postp`, `case` ∈ nom/dat/abl,
  `pronoun` ∈ gen/dat/abl/null, `fa`, `en`, `level` ∈ A1/A2/B1,
  `ex`, `ex_fa`, optional `notes`, `also_case`) and verify every
  combination against a grammar reference before adding.
- `references/postposition-tables.md` — the three case groups, the
  pronoun asymmetry table, and the Persian collision map.
- `references/persian-traps.md` — the Persian-interference errors:
  one Persian word for many Turkish postpositions, `kadar`'s two
  senses, `beri` vs `itibaren`, `dolayı`/`ötürü`/`yüzünden`/`için`,
  and what v1 does not cover.
