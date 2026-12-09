# Persian traps — turkish-postpositions-fa

The errors Persian speakers make with Turkish postpositions, and why.
Each trap is a place where one Persian word covers several Turkish
forms with different cases.

## 1. «برای» is not one postposition

Persian «برای» covers purpose, benefit and cause — Turkish splits
them, but all three use `için` (nominative):

- purpose: `Türkçe öğrenmek için geldim.` (برای یادگیری ترکی آمدم)
- benefit: `Bu kitabı senin için aldım.` (این کتاب را برای تو خریدم)
- cause: `Yağmur yağdığı için gelemedim.` (به خاطر باران نتوانستم بیایم)

The trap is the **case before it**, not the choice of postposition:
`*ben için` → `benim için`; `*eve için` → `ev için`.

## 2. «تا» is two postpositions (and a third word)

- comparison / "about": `kadar` + bare noun — `ev kadar`
  (به اندازهٔ خانه)، `iki saat kadar` (حدود دو ساعت).
- "until": `kadar` + **dative** — `sabaha kadar` (تا صبح)،
  `saat beşe kadar` (تا ساعت پنج)، `eve kadar` (تا خانه).
- formal/literary "until": `dek` / `değin` + **dative** —
  `sabaha dek`, `yarına değin`.

`*sabah kadar` is the classic error: the learner means "until
morning" but writes the comparison form. The checker flags it
(TPP-06).

## 3. «بعد از» / «قبل از» need -den — except durations

- reference point: ablative — `dersten sonra` (بعد از درس)،
  `dersten önce` (قبل از درس).
- duration: **bare** — `üç gün sonra` (سه روز بعد)، `üç gün önce`
  (سه روز پیش)، `iki saat sonra` (دو ساعت بعد).

`*ders sonra` → `dersten sonra` (TPP-04), but `üç gün önce` is
correct and is never flagged. After a verb the clause forms are
needed: `geldikten sonra` (بعد از آمدن)، `gelmeden önce`
(قبل از آمدن) — `*geldi sonra` is TPP-09.

## 4. «به خاطر» / «به دلیل»: dolayı, ötürü, yüzünden, için

Four words, three cases, different registers:

| Word | Case | Register / nuance |
|---|---|---|
| için | nominative | neutral; cause after -DIğI: `yağmur yağdığı için` |
| dolayı | ablative | neutral cause: `yağmurdan dolayı` |
| ötürü | ablative | formal: `hastalıktan ötürü` |
| yüzünden | nominative | **negative** cause only: `yağmur yüzünden geç kaldık` |

`*yağmura yüzünden` is wrong on two counts: `yüzünden` takes a
bare noun, and a dative before it. `Senin yüzünden` (به خاطر تو)
always carries blame — never use it for a neutral cause.

## 5. «درباره»: hakkında vs dair

- `hakkında` — nominative: `kitap hakkında`, `senin hakkında`.
- `dair` — **dative**, formal: `kitaba dair`, `bana dair`.

`*kitap dair` → `kitaba dair`; `*kitaba hakkında` →
`kitap hakkında` (TPP-07).

## 6. «به نظر»: göre takes -e, never the genitive

The nominative group trains learners to say `benim ...` before a
postposition — then they write `*benim göre`. Wrong: `göre` is
dative — `bana göre` (به نظر من)، `habere göre` (طبق خبر)،
`İstanbul'a göre` (نسبت به استانبول). Same for `rağmen`, `karşı`,
`doğru`: `*benim rağmen` → `bana rağmen`.

## 7. beri vs itibaren

Both translate as «از ... به بعد», both take the ablative — but the
direction of time differs:

- `beri` — from a past point **up to now**: `sabahtan beri`
  (از صبح تا حالا).
- `itibaren` — from now/a point **onwards**: `yarından itibaren`
  (از فردا به بعد).

`*yarından beri` for a future start is wrong; `*bugünden beri`
for "from today on" is wrong — use `itibaren`.

## 8. The possessive reading that is NOT an error

`evi için` (for his house) and `evi gibi` (like his house) are
**correct** — `evi` is the 3rd-person possessive, not a wrong
accusative. The checker never flags accusative/genitive-looking
forms before the nominative group. Before the dative/ablative
groups (`*evi göre`) the form is wrong either way, but the fix
depends on the reading (`eve göre` vs `evine göre`), so the
checker lists both instead of guessing (TPP-03/04, no auto-fix).

## 9. «با»: ile, the suffix, and the conjunction

- with / by means of: `arkadaşımla` (با دوستم)، `otobüsle`
  (با اتوبوس).
- "and" between two nouns: `Ali ile Ayşe` (علی و عایشه) — no case
  question at all.
- colloquial pronoun forms: `benle`, `senle` are heard in speech;
  the written standard is `benimle`, `seninle` (TPP-05 flags them
  with that note).

`su` is regular for `ile`: `suyla` (با آب). `suyuyla` is the
possessive (`suyu` = آبِ او) + ile — "with its water".

## 10. What v1 does not cover (roadmap)

- **Spatial postpositional nouns** (`içinde`, `üstünde`, `altında`,
  `önünde`, `arkasında`, `yanında`, `arasında`, `dışında`): they
  take a genitive possessor + possessive suffix (`evin içinde`,
  `evlerin arasında`) — a different pattern from plain
  postpositions, and the subject of a later version.
- **Person-agreeing forms** (`yerime`, `sayende`, `adına`,
  `açımdan`, `peşinde`, `karşısında`): the suffix agrees with the
  person (`benim yerime`, `senin sayende`) — same family, different
  mechanics.
- **`nedeniyle` / `sonucunda` / `gereğince`**: frequent in formal
  writing, with mixed government that needs its own verification
  pass before encoding.
- **`üzere` and `diye`** after verbs (`gelmek üzere`, `gideyim
  diye`): clause-level constructions, not noun postpositions.
- **Genitive nouns before hakkında/yüzünden** (`*evin hakkında`):
  left alone in v1 — the possessive reading makes it ambiguous
  and the checker does not guess.
