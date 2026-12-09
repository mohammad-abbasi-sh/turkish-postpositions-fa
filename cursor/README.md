# Cursor — turkish-postpositions-fa rule

`cursor/turkish-postpositions-fa.mdc` is the Cursor version of this skill. It carries
the same contract in condensed form: never guess a postposition or a case (look it up
with the tool), apply the pronoun asymmetry (benim için / bana göre / benden sonra),
use the -le/-la suffix correctly, and check learner sentences conservatively.

## Install — Cursor

Copy `cursor/turkish-postpositions-fa.mdc` into your project's `.cursor/rules/`
directory (create it if needed). Cursor applies it automatically. The
rule points at the engine script — copy the whole
`skills/turkish-postpositions-fa/` directory into your project, or install the
engine where the rule's commands can find it.

## Install — Windsurf

Copy `cursor/turkish-postpositions-fa.mdc` to `.windsurf/rules/turkish-postpositions-fa.mdc`
in your project. Windsurf loads `.mdc` rules from that directory. Copy
`skills/turkish-postpositions-fa/` alongside it so the script paths resolve.

## Install — Cline / Continue

Cline and Continue use plain Markdown rules:

- **Cline:** copy the contents of `cursor/turkish-postpositions-fa.mdc` (without the
  frontmatter block) into `.clinerules/turkish-postpositions-fa.md`, and copy
  `skills/turkish-postpositions-fa/` into your project.
- **Continue:** copy the same Markdown body into
  `.continue/rules/turkish-postpositions-fa.md`, and copy
  `skills/turkish-postpositions-fa/` into your project.

In both cases the rule's commands assume the engine lives at
`skills/turkish-postpositions-fa/scripts/turkish_postpositions.py` relative to the project
root — keep that layout.

## What it covers

- The no-guessing contract (look up the postposition's case, not from memory).
- The pronoun asymmetry (benim için / bana göre / benden sonra) and the
  onlar exception (onlar için, never *onların için).
- The three case groups (nominative / dative / ablative) and kadar's two
  senses (comparison with a bare noun, "until" with the dative).
- The -le/-la suffix (harmony, y buffer, suyla) and the -DIktAn/-mAdAn
  clauses before sonra/önce.
- The conservative checker (TPP-01..TPP-09) and the guards that keep it
  honest: possessive readings, bare adverbs, verb clauses, measure
  phrases, quoted text.
