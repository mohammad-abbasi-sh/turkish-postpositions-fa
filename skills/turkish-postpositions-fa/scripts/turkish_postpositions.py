#!/usr/bin/env python3
"""turkish-postpositions-fa — Turkish postpositions for Persian speakers.

Zero-dependency (Python stdlib only). A hand-checked A1-B1 table of
30 Turkish postpositions (nominative / dative / ablative government,
with Persian glosses), the full pronoun-case matrix, 156 nouns, 46
verbs, time words, weekdays, months and numbers; a deterministic
sentence checker for the nine error classes Persian speakers make
most often; quizzes and Anki export.

The core fact: Persian maps many Turkish postpositions onto one word
(برای/با/مثل/تا/بعد/قبل/در/به/از), so learners use the wrong
postposition AND the wrong case before it. The asymmetry that matters
most: with pronouns, için/gibi/kadar/hakkında take the GENITIVE
(benim için) while göre/rağmen/karşı/doğru take the DATIVE
(bana göre) and sonra/önce/beri take the ABLATIVE (benden sonra).
Onlar is the exception: onlar için, not *onların için.

Error classes (TPP-01..TPP-09):
  TPP-01  wrong pronoun case before a postposition (ben için ->
          benim için; benim göre -> bana göre; ben sonra ->
          benden sonra; onların için -> onlar için)
  TPP-02  wrong noun case before a nominative postposition
          (eve için -> ev için; evden gibi -> ev gibi)
  TPP-03  wrong noun case before a dative postposition
          (ev göre -> eve göre; evden doğru -> eve doğru)
  TPP-04  wrong noun case before an ablative postposition
          (ders sonra -> dersten sonra; derse önce -> dersten önce)
  TPP-05  ile suffix: wrong harmony or missing buffer y
          (kitaple -> kitapla; arabala -> arabayla;
          benle -> benimle)
  TPP-06  kadar as "until": bare time word or number (sabah kadar ->
          sabaha kadar; saat beş kadar -> saat beşe kadar)
  TPP-07  wrong noun case before a possessive-type postposition
          (eve hakkında -> ev hakkında; kitaba yüzünden ->
          kitap yüzünden)
  TPP-08  kadar with a wrong case: ambiguous between the two senses
          (evden kadar -> ev kadar / eve kadar; message only, no fix)
  TPP-09  finite verb before sonra/önce (geldi sonra ->
          geldikten sonra; geldi önce -> gelmeden önce)

Usage:
  turkish_postpositions.py lookup <postposition> [--json]
  turkish_postpositions.py pron <person> <postposition> [--json]
  turkish_postpositions.py ile <noun> [--json]
  turkish_postpositions.py case <noun> <postposition> [--json]
  turkish_postpositions.py check "<sentence>" [--json]
  turkish_postpositions.py fix "<sentence>" [--json]
  turkish_postpositions.py quiz [--level A1|A2|B1] [--n N] [--seed N] [--answers a,b,c]
  turkish_postpositions.py anki [--level ...] [--kind postpositions|pronouns|nouns|ile|time|verbs|all] [--out file.tsv]
  turkish_postpositions.py list [--group nom|dat|abl] [--level ...]

Exit codes: 0 = ok / no findings · 1 = not found / findings ·
2 = usage error.
"""
import json
import os
import random
import re
import sys

VOWELS = "aeıioöuü"
BACK = set("aıou")
VOICELESS = set("f s ş h p ç t k".split())
SOFTEN = {"p": "b", "ç": "c", "t": "d", "k": "ğ"}

CASE_FA = {"nom": "Nominative — حالت فاعلی (بدون پسوند)",
           "dat": "Dative -(y)A — حالت «به»",
           "abl": "Ablative -DAn — حالت «از»",
           "gen": "Genitive -(n)In — حالت اضافه (مالکیت)",
           "acc": "Accusative -(y)I — حالت مفعولی",
           "loc": "Locative -DA — حالت «در»"}
CASE_SHORT = {"nom": "Nom", "dat": "Dat", "abl": "Abl",
              "gen": "Gen", "acc": "Acc", "loc": "Loc"}

RULES = {
    "TPP-01": "حالت ضمیر اشتباه قبل از حرف اضافه (wrong pronoun case)",
    "TPP-02": "حالت اسم اشتباه قبل از حرف اضافهٔ اسمی (wrong noun case, nominative group)",
    "TPP-03": "حالت اسم اشتباه قبل از حرف اضافهٔ -e (wrong noun case, dative group)",
    "TPP-04": "حالت اسم اشتباه قبل از حرف اضافهٔ -den (wrong noun case, ablative group)",
    "TPP-05": "پسوند -le/-la اشتباه: هماهنگی یا y واسط (ile suffix harmony/buffer)",
    "TPP-06": "«kadar» در معنی «تا»: کلمهٔ زمانی بدون حالت -e (kadar until-sense)",
    "TPP-07": "حالت اسم اشتباه قبل از حرف اضافهٔ مالکیتی (wrong noun case, possessive-type group)",
    "TPP-08": "«kadar» با حالت اشتباه: دو معنی، بدون اصلاح خودکار (kadar ambiguous case)",
    "TPP-09": "فعل صرف‌شده قبل از sonra/önce (finite verb + sonra/önce)",
}

# Possessive-type postpositions (case-forms of nouns with a 3rd-person
# possessive suffix: hak + ı + nda, yüz + ü + nden, taraf + ı + ndan).
# They behave like the nominative group, but deserve their own rule
# code and message, because the Persian gloss ("درباره"، "به خاطر"،
# "توسط") hides the pattern.
POSSESSIVE_TYPE = {"hakkında", "yüzünden", "tarafından"}
# Noun-only postpositions: no pronoun complement exists, so the
# pronoun check is skipped for them entirely.
NOUN_ONLY = {"boyunca", "vasıtasıyla", "itibarıyla", "bakımından",
             "amacıyla", "sırasında", "esnasında"}
# Time-unit nouns: a bare one after a number is a duration
# ("üç gün önce" = three days ago — correct, no case suffix).
TIME_UNITS = {"saniye", "dakika", "saat", "gün", "hafta", "ay", "yıl"}
QUANTIFIERS = {"birkaç", "çok", "kaç", "az"}
# "sula" is the imperative of sulamak (to water) as well as a
# misspelled ile-form of su; the checker leaves it alone.
ILE_EXCLUDE = {"sula"}
# Colloquial pronoun + ile forms (standard: benimle, seninle, ...).
COLLOQUIAL_ILE = {
    "benle": "benimle", "senle": "seninle", "onla": "onunla",
    "bizle": "bizimle", "sizle": "sizinle",
    "bunla": "bununla", "şunla": "şununla",
}
CASES = ["nom", "acc", "dat", "loc", "abl", "gen"]


def _data_path():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "..", "data", "postpositions.json")


def load_data():
    with open(_data_path(), encoding="utf-8") as f:
        return json.load(f)


DATA = load_data()
POSTPS = {p["postp"]: p for p in DATA["postpositions"]}
POSTP_NAMES = set(POSTPS)
PRONOUNS = DATA["pronouns"]
NOUNS = {n["tr"]: n for n in DATA["nouns"]}
TIME_WORDS = {w["tr"]: w for w in DATA["time_words"]}
WEEKDAYS = {w["tr"]: w for w in DATA["weekdays"]}
MONTHS = {w["tr"]: w for w in DATA["months"]}
NUMBERS = {w["tr"]: w for w in DATA["numbers"]}
VERBS = DATA["verbs"]
# Every word that can carry a case suffix, keyed by its Turkish form.
# Time words, weekdays, months and numbers are nouns too; weekdays and
# months are proper nouns (apostrophe before suffixes).
ALL_WORDS = {}
for _src in (NOUNS, TIME_WORDS):
    ALL_WORDS.update(_src)
for _src in (WEEKDAYS, MONTHS):
    for _k, _v in _src.items():
        _v = dict(_v)
        _v["proper"] = True
        ALL_WORDS[_k] = _v
ALL_WORDS.update(NUMBERS)


def _lower(s):
    """Turkish-aware lowercase: İ->i, I->ı before Python's .lower()."""
    return s.replace("İ", "i").replace("I", "ı").lower()


# ---------------------------------------------------------------- harmony helpers

def _last_vowel(s):
    for ch in reversed(s):
        if ch in VOWELS:
            return ch
    return "e"


def _two(v):
    """2-way harmony: back vowel -> a, front vowel -> e."""
    return "a" if v in BACK else "e"


def _four(v):
    """4-way harmony: a/ı -> ı, e/i -> i, o/u -> u, ö/ü -> ü."""
    return {"a": "ı", "ı": "ı", "e": "i", "i": "i",
            "o": "u", "u": "u", "ö": "ü", "ü": "ü"}[v]


def _vowel_count(s):
    return sum(1 for ch in s if ch in VOWELS)


def _stem_v(entry):
    """Stem before vowel-initial suffixes: softened, dropped, or the
    curated stem_v. Monosyllables never soften (et->eti, süt->sütü)
    except the curated soften:true words (renk->rengi); proper nouns
    never soften; loanwords flagged soften:false never soften."""
    if entry.get("stem_v"):
        return entry["stem_v"]
    s = entry["tr"]
    if entry.get("drop"):
        # Remove the second-syllable vowel: şehir->şehr, vakit->vakt.
        for i in range(len(s) - 2, -1, -1):
            if s[i] in VOWELS and i > 0:
                return s[:i] + s[i + 1:]
        return s
    if entry.get("proper") or entry.get("soften") is False:
        return s
    if s[-1] not in SOFTEN:
        return s
    if _vowel_count(s) == 1 and entry.get("soften") is not True:
        return s
    return s[:-1] + SOFTEN[s[-1]]


def _harmony_vowel(entry):
    """The vowel that drives suffix harmony for this word: 'e' for
    front-harmony loanwords (saat, hayat); for drop nouns the ORIGINAL
    stem's last vowel (vakit -> vakti, not *vaktı); otherwise the
    stem's last vowel."""
    if entry.get("front"):
        return "e"
    return _last_vowel(entry["tr"])


# ---------------------------------------------------------------- form generation

def noun_case_form(entry, case, plural=False):
    """The surface form of one word in one case. entry may be a word
    dict or its Turkish string. Cases: nom/acc/dat/loc/abl/gen."""
    if isinstance(entry, str):
        entry = ALL_WORDS[entry]
    if case not in CASES:
        raise ValueError("unknown case: %s" % case)
    if plural and entry.get("proper"):
        raise ValueError("proper noun %s takes no plural" % entry["tr"])
    stem = entry["tr"]
    proper = bool(entry.get("proper"))
    is_su = entry.get("special") == "su"
    lv = _harmony_vowel(entry)

    def _ap(text):
        return ("'" + text) if proper else text

    if plural:
        base = stem + "l" + _two(_last_vowel(stem)) + "r"
        if case == "nom":
            return base
        lv2 = _last_vowel(base)
        if case == "acc":
            return base + _four(lv2)
        if case == "dat":
            return base + _two(lv2)
        if case == "loc":
            return base + "d" + _two(lv2)
        if case == "abl":
            return base + "d" + _two(lv2) + "n"
        if case == "gen":
            return base + _four(lv2) + "n"

    if case == "nom":
        return stem
    if case in ("acc", "dat", "gen"):
        cur = _stem_v(entry)
        if is_su:
            # su takes the y buffer everywhere: suyu, suya, suyun.
            vowel = _four(lv) if case in ("acc", "gen") else _two(lv)
            tail = "n" if case == "gen" else ""
            return cur + "y" + vowel + tail
        if case == "acc":
            vowel = _four(lv)
            tail = ""
        elif case == "dat":
            vowel = _two(lv)
            tail = ""
        else:
            vowel = _four(lv)
            tail = "n"
        if cur[-1] in VOWELS:
            buf = "y" if case in ("acc", "dat") else "n"
            return cur + _ap(buf + vowel + tail)
        return cur + _ap(vowel + tail)
    # locative / ablative: consonant-initial suffixes, full stem.
    d = "t" if stem[-1] in VOICELESS else "d"
    if case == "loc":
        return stem + _ap(d + _two(lv))
    return stem + _ap(d + _two(lv) + "n")


def ile_form(entry, plural=False):
    """The attached -le/-la form of one word: evle, kitapla, arabayla,
    suyla, İstanbul'la, evlerle. (su is regular here: su + yla =
    suyla, 'with water'; suyuyla is the possessive suyu + ile,
    'with its water'.)"""
    if isinstance(entry, str):
        entry = ALL_WORDS[entry]
    if plural and entry.get("proper"):
        raise ValueError("proper noun %s takes no plural" % entry["tr"])
    stem = entry["tr"]
    proper = bool(entry.get("proper"))
    if plural:
        base = stem + "l" + _two(_last_vowel(stem)) + "r"
        return base + "l" + _two(_last_vowel(base))
    lv = _harmony_vowel(entry)
    suf = "l" + _two(lv)
    if stem[-1] in VOWELS:
        suf = "y" + suf
    if proper:
        return stem + "'" + suf
    return stem + suf


def pronoun_form(person, postp):
    """The correct pronoun form before a postposition: 'benim için',
    'bana göre', 'benden sonra', 'benimle' (ile), 'onlar için'
    (the onlar exception — nominative, never *onların için)."""
    p = POSTPS.get(postp)
    if p is None:
        raise ValueError("unknown postposition: %s" % postp)
    forms = PRONOUNS.get(person)
    if forms is None:
        raise ValueError("unknown person: %s" % person)
    if p["pronoun"] is None:
        raise ValueError("«%s» takes no pronoun complement" % postp)
    if postp == "ile":
        return forms["ile"]
    if p["pronoun"] == "gen" and person == "onlar":
        return "onlar"
    return forms[p["pronoun"]]


def lookup_postp(name):
    return POSTPS.get(name)


def suggest_postp(name):
    cands = [p for p in POSTPS
             if p.startswith(name[:3]) or name[:3] in p]
    return sorted(cands)[:5]


# ---------------------------------------------------------------- indexes

def _build_word_index():
    """Map every surface form of every word -> (word, plural, case).
    Includes the ile-forms (case 'ile') so 'evle için' is decidable."""
    idx = {}
    for tr, entry in ALL_WORDS.items():
        for plural in (False, True):
            if plural and entry.get("proper"):
                continue
            for case in CASES:
                form = noun_case_form(entry, case, plural)
                idx.setdefault(_lower(form), []).append((tr, plural, case))
        form = ile_form(entry)
        idx.setdefault(_lower(form), []).append((tr, False, "ile"))
        if not entry.get("proper"):
            form = ile_form(entry, plural=True)
            idx.setdefault(_lower(form), []).append((tr, True, "ile"))
    return idx


def _build_pronoun_index():
    idx = {}
    for person, forms in PRONOUNS.items():
        for case, form in forms.items():
            if case == "fa":
                continue
            idx.setdefault(_lower(form), []).append((person, case))
    return idx


def _verb_forms(entry):
    """Finite forms of one verb: past, present (-yor), -miş, -mAdAn,
    -DIktAn. Returns {surface: kind}."""
    stem = entry["stem"]
    yor_stem = entry.get("yor_stem", stem)
    lv = _last_vowel(stem)
    out = {}
    # past -DI: stem + d/t + I (4-way)
    d = "t" if stem[-1] in VOICELESS else "d"
    out[stem + d + _four(lv)] = "past"
    # present -yor
    if yor_stem[-1] in VOWELS:
        out[yor_stem + "yor"] = "pres"
    else:
        out[yor_stem + _four(_last_vowel(yor_stem)) + "yor"] = "pres"
    # -miş
    out[stem + "m" + _four(lv) + "ş"] = "mis"
    # -mAdAn (before önce)
    a = _two(lv)
    out[stem + "m" + a + "d" + _two(a) + "n"] = "meden"
    # -DIktAn (before sonra)
    i = _four(lv)
    out[stem + d + i + "k" + "t" + _two(i) + "n"] = "dikten"
    return out


def _build_verb_index():
    idx = {}
    for entry in VERBS:
        for form, kind in _verb_forms(entry).items():
            idx.setdefault(_lower(form), []).append((entry, kind))
    return idx


WORD_INDEX = None
PRONOUN_INDEX = None
VERB_INDEX = None


def word_index():
    global WORD_INDEX
    if WORD_INDEX is None:
        WORD_INDEX = _build_word_index()
    return WORD_INDEX


def pronoun_index():
    global PRONOUN_INDEX
    if PRONOUN_INDEX is None:
        PRONOUN_INDEX = _build_pronoun_index()
    return PRONOUN_INDEX


def verb_index():
    global VERB_INDEX
    if VERB_INDEX is None:
        VERB_INDEX = _build_verb_index()
    return VERB_INDEX


def analyze_complement(tok):
    """Classify the token before a postposition. Returns a dict with
    kind 'pronoun' | 'word' | 'verb' | 'ile-word', or None when the
    token is not decidable (unknown words are never flagged)."""
    low = _lower(tok)
    hits = pronoun_index().get(low)
    if hits:
        person, case = hits[0]
        return {"kind": "pronoun", "person": person, "case": case,
                "token": tok}
    hits = word_index().get(low)
    if hits:
        tr, plural, case = hits[0]
        entry = ALL_WORDS[tr]
        kind = "time" if tr in TIME_WORDS else (
            "weekday" if tr in WEEKDAYS else (
                "month" if tr in MONTHS else (
                    "number" if tr in NUMBERS else "noun")))
        return {"kind": kind, "word": tr, "entry": entry,
                "plural": plural, "case": case, "token": tok}
    hits = verb_index().get(low)
    if hits:
        entry, form = hits[0]
        return {"kind": "verb", "verb": entry, "form": form,
                "token": tok}
    return None


def _is_infinitive(tok):
    return _lower(tok).endswith(("mek", "mak"))


_VERB_STEMS = {v["stem"] for v in VERBS} | \
    {v["yor_stem"] for v in VERBS if "yor_stem" in v}


def _next_is_verb(toks, pi):
    """True when the token after position pi looks like a verb
    (a known stem, a finite form, or an infinitive). Used by the
    predicate guard for doğru/başka."""
    if pi + 1 >= len(toks):
        return False
    nxt = _lower(toks[pi + 1])
    return nxt in _VERB_STEMS or nxt in verb_index() \
        or _is_infinitive(toks[pi + 1])


# ---------------------------------------------------------------- sentence checking

def tokenize(sentence):
    """Split on whitespace, strip sentence punctuation (never the
    apostrophe — İstanbul'a must survive), normalize curly quotes."""
    sentence = sentence.replace("’", "'").replace("‘", "'")
    toks = []
    for raw in sentence.strip().split():
        toks.append(raw.strip(".,!?;:\"«»()[]"))
    return [t for t in toks if t]


def _quote_spans(sentence):
    spans = []
    for m in re.finditer(r"«[^»]*»|\"[^\"]*\"", sentence):
        spans.append((m.start(), m.end()))
    return spans


def _join(toks, sentence):
    out = " ".join(toks)
    if sentence.strip().endswith((".", "!", "?")):
        out += sentence.strip()[-1]
    return out


def _cap_first(s):
    """Capitalize the first letter, Turkish-aware (i -> İ, ı -> I)."""
    if not s:
        return s
    if s[0] == "i":
        return "İ" + s[1:]
    if s[0] == "ı":
        return "I" + s[1:]
    return s[0].upper() + s[1:]


def _replace_token(toks, idx, new, sentence):
    fixed = list(toks)
    # Keep sentence-initial capitalization: "Ben için" -> "Benim için".
    if idx == 0 and toks[0][:1].isupper():
        new = _cap_first(new)
    fixed[idx] = new
    return _join(fixed, sentence)


def _pronoun_fix_message(postp, person, got, want, group_fa):
    return ("«%s» با ضمیر حالت %s می‌خواهد: «%s %s»، نه «%s %s»."
            % (postp, group_fa, want, postp, got, postp))


def _check_pronoun(toks, pi, postp, comp, sentence):
    """TPP-01: pronoun before a postposition. Returns a finding or
    None. kadar is special: genitive (comparison) and dative (until)
    are both correct; anything else lists both options, no auto-fix."""
    p = POSTPS[postp]
    if p["pronoun"] is None:
        return None
    person, case = comp["person"], comp["case"]
    group = p["pronoun"]
    if postp == "yana" and person == "bu" and case == "nom":
        # "bu yana" is a fixed time phrase ("dünden bu yana" =
        # since yesterday), not a pronoun error.
        return None
    if postp == "kadar":
        if case in ("gen", "dat"):
            return None
        if person == "onlar" and case == "nom":
            # The onlar exception: "onlar kadar" (comparison) is
            # correct, like "onlar için".
            return None
        want_gen = pronoun_form(person, "kadar")
        want_dat = PRONOUNS[person]["dat"]
        return {
            "rule": "TPP-01", "error": "pronoun-case",
            "got": sentence,
            "message": ("«kadar» با ضمیر دو شکل درست دارد: مقایسه با حالت مالکیت "
                        "«%s kadar» (به اندازهٔ %s) یا «تا» با حالت -e «%s kadar»؛ "
                        "«%s kadar» هیچ‌کدام نیست.")
                        % (want_gen, PRONOUNS[person]["fa"], want_dat,
                           comp["token"])}
    want = pronoun_form(person, postp)
    if _lower(comp["token"]) == _lower(want):
        return None
    if postp == "ile":
        # Genitive + separate "ile" ("benim ile") is correct, as is
        # the attached form ("benimle"). Only a wrong-case pronoun
        # before separate "ile" is an error — and the fix absorbs
        # the "ile" into the pronoun form ("ben ile" -> "benimle",
        # not *"benimle ile").
        if case == "gen":
            return None
        fixed = list(toks)
        if pi - 1 == 0 and toks[0][:1].isupper():
            want = _cap_first(want)
        fixed[pi - 1:pi + 1] = [want]
        return {
            "rule": "TPP-01", "error": "pronoun-case",
            "got": sentence,
            "want": _join(fixed, sentence),
            "message": _pronoun_fix_message(
                postp, person, comp["token"], want, "مالکیت + ile")}
    group_fa = {"gen": "مالکیت (benim/senin/...)",
                "dat": "-e (bana/sana/...)",
                "abl": "-den (benden/senden/...)"}[group]
    return {
        "rule": "TPP-01", "error": "pronoun-case",
        "got": sentence,
        "want": _replace_token(toks, pi - 1, want, sentence),
        "message": _pronoun_fix_message(postp, person, comp["token"],
                                        want, group_fa)}


def _check_word(toks, pi, postp, comp, sentence):
    """TPP-02/03/04/06/07/08: a known word before a postposition."""
    p = POSTPS[postp]
    group = p["case"]
    case = comp["case"]
    tr = comp["word"]
    entry = comp["entry"]
    plural = comp["plural"]
    kind = comp["kind"]

    # --- kadar: the two-sense postposition (TPP-06 / TPP-08)
    if postp == "kadar":
        return _check_kadar(toks, pi, comp, sentence)
    # --- duration guard: number + time unit before önce/sonra
    # ("üç gün önce", "iki saat sonra") is correct, no case suffix.
    if postp in ("önce", "sonra") and kind in ("noun", "time") \
            and case == "nom" and tr in TIME_UNITS and pi >= 2:
        prev = _lower(toks[pi - 2])
        if prev in NUMBERS or prev in QUANTIFIERS:
            return None
    # --- beri with a duration is an idiom, not a case error:
    # "üç gündür" is the form; leave "üç gün beri" alone.
    if postp == "beri" and kind in ("noun", "time") and case == "nom" \
            and tr in TIME_UNITS and pi >= 2 \
            and _lower(toks[pi - 2]) in NUMBERS:
        return None

    # accusative/genitive-looking complements are ambiguous: they may
    # be 3rd-person possessive forms ("evi için" = for his house is
    # correct; "evi göre" would need "evine göre" or "eve göre").
    # Before the nominative group the possessive reading is correct,
    # so never flag; before the dative/ablative groups flag with a
    # message listing both options, but no auto-fix.
    if case in ("acc", "gen"):
        if group == "nom":
            return None
        want_bare = noun_case_form(entry, group, plural)
        # possessive + case: ev-i-ne / ev-i-nden (buffer n after the
        # possessive vowel). Build it from the bare possessive form.
        poss = noun_case_form(entry, "acc", plural)
        if group == "dat":
            want_poss = poss + "n" + _two(_last_vowel(poss))
        else:
            d = "t" if poss[-1] in VOICELESS else "d"
            want_poss = poss + "n" + d + _two(_last_vowel(poss)) + "n"
        return {
            "rule": "TPP-03" if group == "dat" else "TPP-04",
            "error": "noun-case",
            "got": sentence,
            "message": ("«%s %s» درست نیست؛ اگر «%s» ساده است درستش «%s %s» است، "
                        "و اگر «%s» مالکیت دارد (خانهٔ او) درستش «%s %s» است."
                        % (comp["token"], postp, tr, want_bare, postp,
                           tr, want_poss, postp))}
    if case == "ile":
        # An ile-form before a postposition: "evle için" -> "ev için".
        if group == "nom":
            want = noun_case_form(entry, "nom", plural)
            rule = "TPP-07" if postp in POSSESSIVE_TYPE else "TPP-02"
            return {
                "rule": rule, "error": "noun-case",
                "got": sentence,
                "want": _replace_token(toks, pi - 1, want, sentence),
                "message": ("«%s» با اسم ساده می‌آید، نه با پسوند -le/-la: "
                            "«%s %s»، نه «%s %s»."
                            % (postp, want, postp, comp["token"], postp))}
        want = noun_case_form(entry, group, plural)
        return {
            "rule": "TPP-03" if group == "dat" else "TPP-04",
            "error": "noun-case",
            "got": sentence,
            "want": _replace_token(toks, pi - 1, want, sentence),
            "message": ("«%s» حالت %s می‌خواهد: «%s %s»، نه «%s %s»."
                        % (postp, CASE_FA[group], want, postp,
                           comp["token"], postp))}
    if case == group:
        return None
    # Wrong case, unambiguous fix: strip to the required case.
    want = noun_case_form(entry, group, plural)
    if group == "nom":
        rule = "TPP-07" if postp in POSSESSIVE_TYPE else "TPP-02"
        return {
            "rule": rule, "error": "noun-case",
            "got": sentence,
            "want": _replace_token(toks, pi - 1, want, sentence),
            "message": ("«%s» با اسم ساده می‌آید: «%s %s»، نه «%s %s»."
                        % (postp, want, postp, comp["token"], postp))}
    return {
        "rule": "TPP-03" if group == "dat" else "TPP-04",
        "error": "noun-case",
        "got": sentence,
        "want": _replace_token(toks, pi - 1, want, sentence),
        "message": ("«%s» حالت %s می‌خواهد: «%s %s»، نه «%s %s»."
                    % (postp, CASE_FA[group], want, postp,
                       comp["token"], postp))}


def _check_kadar(toks, pi, comp, sentence):
    """kadar: bare noun = comparison (correct); dative = until
    (correct); bare time word / number = until without its -e
    (TPP-06); ablative/locative = wrong in both senses (TPP-08,
    message only); accusative/genitive = possessive reading, skip."""
    case = comp["case"]
    tr = comp["word"]
    entry = comp["entry"]
    plural = comp["plural"]
    kind = comp["kind"]
    if case in ("nom", "dat"):
        # Bare time word / number before kadar is the until-sense
        # without its dative: "sabah kadar" -> "sabaha kadar".
        if case == "nom" and kind in ("time", "weekday", "month",
                                      "number"):
            # A measure phrase is the approximator, not "until":
            # "iki saat kadar" (about two hours) is correct.
            if kind == "time" and tr in TIME_UNITS and pi >= 2 \
                    and _lower(toks[pi - 2]) in NUMBERS:
                return None
            # A number before a following noun is the approximator:
            # "beş kadar elma" (about five apples) is correct.
            if kind == "number" and pi + 1 < len(toks):
                nxt = analyze_complement(toks[pi + 1])
                if nxt is not None and nxt["kind"] in ("noun", "time"):
                    return None
            want = noun_case_form(entry, "dat", plural)
            return {
                "rule": "TPP-06", "error": "kadar-until",
                "got": sentence,
                "want": _replace_token(toks, pi - 1, want, sentence),
                "message": ("«kadar» در معنی «تا» حالت -e می‌خواهد: "
                            "«%s kadar»، نه «%s kadar»."
                            % (want, comp["token"]))}
        return None
    if case in ("acc", "gen"):
        return None
    # ablative / locative / ile before kadar: wrong in both senses.
    want_nom = noun_case_form(entry, "nom", plural)
    want_dat = noun_case_form(entry, "dat", plural)
    return {
        "rule": "TPP-08", "error": "kadar-case",
        "got": sentence,
        "message": ("«kadar» دو معنی دارد: مقایسه با اسم ساده («%s kadar») "
                    "و «تا» با حالت -e («%s kadar»)؛ «%s kadar» هیچ‌کدام نیست."
                    % (want_nom, want_dat, comp["token"]))}


def _check_verb(toks, pi, postp, comp, sentence):
    """TPP-09 and the verb guards. A finite verb before sonra/önce
    needs -DIktAn / -mAdAn; a verb form before gibi (as if) or an
    infinitive before için (purpose) is correct and left alone."""
    verb = comp["verb"]
    form = comp["form"]
    stem = verb["stem"]
    if postp == "gibi":
        return None  # "gelmiş gibi", "yapıyor gibi" = as if
    if postp == "için":
        return None  # "gelmek için", "gelmem için" = purpose
    if postp not in ("sonra", "önce"):
        return None
    if form in ("dikten", "meden"):
        if postp == "sonra" and form == "dikten":
            return None
        if postp == "önce" and form == "meden":
            return None
        # "-DIktAn önce" -> "-mAdAn önce"; "-mAdAn sonra" ->
        # "-DIktAn sonra".
    lv = _last_vowel(stem)
    d = "t" if stem[-1] in VOICELESS else "d"
    if postp == "sonra":
        i = _four(lv)
        want = stem + d + i + "k" + "t" + _two(i) + "n"
        rule_msg = ("بعد از فعل، «sonra» به شکل -DIktAn می‌آید: "
                    "«%s sonra»، نه «%s sonra».")
    else:
        a = _two(lv)
        want = stem + "m" + a + "d" + _two(a) + "n"
        rule_msg = ("بعد از فعل، «önce» به شکل -mAdAn می‌آید: "
                    "«%s önce»، نه «%s önce».")
    return {
        "rule": "TPP-09", "error": "verb-clause",
        "got": sentence,
        "want": _replace_token(toks, pi - 1, want, sentence),
        "message": rule_msg % (want, comp["token"])}


def _check_ile_token(tok):
    """TPP-05: the attached -le/-la form of a known word. Returns
    (expected, entry) when the token is a wrong ile-form, else None."""
    low = _lower(tok)
    if low in ILE_EXCLUDE:
        return None
    if low in COLLOQUIAL_ILE:
        return (COLLOQUIAL_ILE[low], None)
    for suf in ("yla", "yle", "la", "le"):
        if not low.endswith(suf):
            continue
        stem = low[:-len(suf)].rstrip("'")
        entry = ALL_WORDS.get(stem)
        if entry is not None:
            expected = ile_form(entry)
            return (expected, entry) if low != _lower(expected) else None
        if stem.endswith(("ler", "lar")):
            base = stem[:-3]
            entry = ALL_WORDS.get(base)
            if entry is not None and not entry.get("proper"):
                expected = ile_form(entry, plural=True)
                return (expected, entry) if low != _lower(expected) else None
        return None
    return None


def check_sentence(sentence):
    """Check one Turkish sentence for postposition errors.

    Conservative: only flags what it can decide — a wrong pronoun
    case (TPP-01), a wrong noun case before a postposition
    (TPP-02/03/04/07), a wrong ile suffix (TPP-05), kadar's
    until-sense without its dative (TPP-06), an ambiguous kadar case
    (TPP-08, message only), or a finite verb before sonra/önce
    (TPP-09). Unknown words, quoted text, bare adverbs (sonra/önce
    without a complement), verb clauses (-DIktAn sonra, -mAdAn önce,
    -mAk için, -mış gibi) and measure phrases (iki saat kadar) are
    left alone. Returns a list of finding dicts (empty = no findings).
    """
    toks = tokenize(sentence)
    if len(toks) < 2:
        return [{"error": "usage", "rule": None,
                 "message": "جمله باید دست‌کم دو کلمه داشته باشد، مثل: Ben senin için geldim"}]
    spans = _quote_spans(sentence)
    # Character offsets of tokens, for the quoted-text guard.
    offsets = []
    pos = 0
    for t in toks:
        i = sentence.find(t, pos)
        offsets.append((i, i + len(t)))
        pos = i + len(t)

    def _in_quotes(idx):
        s, e = offsets[idx]
        return any(s >= a and e <= b for a, b in spans)

    # ---- postposition checks (first finding wins; fix() iterates)
    for pi, tok in enumerate(toks):
        postp = _lower(tok)
        if postp not in POSTP_NAMES:
            continue
        if _in_quotes(pi):
            continue
        if pi == 0:
            continue  # adverb use: "Sonra gel", "Önce kahvaltı yaptım"
        comp = analyze_complement(toks[pi - 1])
        if comp is None:
            # Unknown complement — never flag. But an infinitive
            # before için and a verb form before gibi are correct
            # by construction, so nothing to do here either.
            continue
        if comp["kind"] == "pronoun":
            # Predicate guard: "doğru" and "başka" are also a
            # predicate adjective / adjective ("Bu doğru." = this is
            # right; "Bu başka bir şey." = this is something else).
            # With a nominative demonstrative before them and no verb
            # after, the adjective reading wins — leave it alone.
            # With a verb after ("Bu doğru yürü."), the postposition
            # reading is the only one, so check it.
            if postp in ("doğru", "başka") \
                    and comp["person"] in ("bu", "şu", "o") \
                    and comp["case"] == "nom" \
                    and not _next_is_verb(toks, pi):
                continue
            f = _check_pronoun(toks, pi, postp, comp, sentence)
        elif comp["kind"] == "verb":
            f = _check_verb(toks, pi, postp, comp, sentence)
        else:
            # "yedi" is both the number seven and the past of yemek
            # (ate): before sonra/önce the two readings need different
            # fixes ("yediden önce" vs "yemeden önce"), so flag with
            # a message and no auto-fix.
            if postp in ("sonra", "önce") and comp["kind"] == "number" \
                    and _lower(toks[pi - 1]) in verb_index():
                verb = verb_index()[_lower(toks[pi - 1])][0][0]
                stem = verb["stem"]
                lv = _last_vowel(stem)
                d = "t" if stem[-1] in VOICELESS else "d"
                i = _four(lv)
                dikten = stem + d + i + "k" + "t" + _two(i) + "n"
                a = _two(lv)
                meden = stem + "m" + a + "d" + _two(a) + "n"
                want_num = noun_case_form(comp["entry"], "abl")
                want_verb = dikten if postp == "sonra" else meden
                return [{
                    "rule": "TPP-09", "error": "verb-clause",
                    "got": sentence,
                    "message": ("«%s» هم عدد هفت است و هم گذشتهٔ «%s» (خوردن)؛ "
                                "اگر عدد است درستش «%s %s» و اگر فعل است درستش "
                                "«%s %s» است."
                                % (comp["token"], verb["inf"], want_num,
                                   postp, want_verb, postp))}]
            f = _check_word(toks, pi, postp, comp, sentence)
        if f is not None:
            return [f]

    # ---- TPP-05: ile suffix on any token (no separate postposition)
    for i, tok in enumerate(toks):
        if _in_quotes(i):
            continue
        if _lower(tok) == "ile":
            continue
        res = _check_ile_token(tok)
        if res is None:
            continue
        expected, entry = res
        if entry is None:
            # colloquial pronoun + ile ("benle" -> "benimle")
            return [{
                "rule": "TPP-05", "error": "ile-suffix",
                "got": sentence,
                "want": _replace_token(toks, i, expected, sentence),
                "message": ("«%s» در نوشتار رسمی درست نیست؛ «%s» بگویید "
                            "(در گفتار عامیانه «%s» هم شنیده می‌شود)."
                            % (tok, expected, tok))}]
        return [{
            "rule": "TPP-05", "error": "ile-suffix",
            "got": sentence,
            "want": _replace_token(toks, i, expected, sentence),
            "message": ("پسوند -le/-la هماهنگی واکه‌ای دارد و بعد از واکه y واسط "
                        "می‌گیرد: «%s»، نه «%s»." % (expected, tok))}]
    return []


def fix_sentence(sentence):
    """Apply fixes until clean (max 4 passes). Returns (fixed, findings).

    Stops at a finding without a 'want' (ambiguous fix — the message
    lists the options instead of guessing one).
    """
    current = sentence
    all_findings = []
    for _ in range(4):
        findings = check_sentence(current)
        if not findings or "want" not in findings[0]:
            if findings:
                all_findings.extend(findings)
            break
        all_findings.extend(findings)
        current = findings[0]["want"]
    return current, all_findings

# ---------------------------------------------------------------- quiz / anki

def quiz_questions(n, level=None, seed=None):
    rng = random.Random(seed)
    postps = [p for p in DATA["postpositions"]
              if level is None or p["level"] == level]
    postps.sort(key=lambda p: p["postp"])
    nouns = [v for v in DATA["nouns"]
             if level is None or v["level"] == level]
    nouns.sort(key=lambda v: v["tr"])
    persons = sorted(PRONOUNS)
    kinds = ["case", "pronoun", "ile", "kadar", "verbs"]
    out = []
    for _ in range(n):
        kind = rng.choice(kinds)
        if kind == "case":
            p = rng.choice(postps)
            case_fa = {"nom": "Nominative (اسم ساده)",
                       "dat": "Dative (-e)",
                       "abl": "Ablative (-den)"}[p["case"]]
            q = {"kind": "case",
                 "q": "حرف اضافهٔ «%s» (%s) چه حالتی می‌خواهد؟ (پاسخ: nominative / dative / ablative)"
                     % (p["postp"], p["fa"]),
                 "want": p["case"],
                 "want_fa": case_fa,
                 "explain": "«%s» + %s. مثال: %s"
                            % (p["postp"], case_fa, p["ex"])}
        elif kind == "pronoun":
            p = rng.choice([x for x in postps if x["pronoun"] is not None])
            person = rng.choice(persons)
            want = pronoun_form(person, p["postp"])
            q = {"kind": "pronoun",
                 "q": "___ %s — ضمیر «%s» (%s) چه شکلی می‌گیرد؟"
                     % (p["postp"], person, PRONOUNS[person]["fa"]),
                 "want": want,
                 "want_fa": want,
                 "explain": "«%s» با ضمیر حالت %s می‌خواهد: «%s %s»."
                            % (p["postp"], p["pronoun"], want, p["postp"])}
        elif kind == "ile":
            e = rng.choice(nouns)
            want = ile_form(e["tr"])
            q = {"kind": "ile",
                 "q": "«%s» (%s) + پسوند -le/-la؟"
                     % (e["tr"], e["fa"]),
                 "want": want,
                 "want_fa": want,
                 "explain": "«%s» + -le/-la = «%s»." % (e["tr"], want)}
        elif kind == "kadar":
            w = rng.choice(DATA["time_words"] + DATA["numbers"])
            want = noun_case_form(w["tr"], "dat")
            q = {"kind": "kadar",
                 "q": "«%s» (%s) + «kadar» در معنی «تا»؟"
                     % (w["tr"], w["fa"]),
                 "want": want,
                 "want_fa": want,
                 "explain": "«kadar» در معنی «تا» حالت -e می‌خواهد: "
                            "«%s kadar»." % want}
        else:
            v = rng.choice(VERBS)
            after = rng.choice(["sonra", "önce"])
            stem = v["stem"]
            lv = _last_vowel(stem)
            d = "t" if stem[-1] in VOICELESS else "d"
            if after == "sonra":
                i = _four(lv)
                want = stem + d + i + "k" + "t" + _two(i) + "n"
                past = stem + d + _four(lv)
                q = {"kind": "verbs",
                     "q": "«%s %s» درستش؟ (فعل: %s — %s)"
                         % (past, after, v["inf"], v["fa"]),
                     "want": want + " " + after,
                     "want_fa": want + " " + after,
                     "explain": "بعد از فعل، «sonra» به شکل -DIktAn "
                                "می‌آید: «%s sonra»." % want}
            else:
                a = _two(lv)
                want = stem + "m" + a + "d" + _two(a) + "n"
                past = stem + d + _four(lv)
                q = {"kind": "verbs",
                     "q": "«%s %s» درستش؟ (فعل: %s — %s)"
                         % (past, after, v["inf"], v["fa"]),
                     "want": want + " " + after,
                     "want_fa": want + " " + after,
                     "explain": "بعد از فعل، «önce» به شکل -mAdAn "
                                "می‌آید: «%s önce»." % want}
        out.append(q)
    return out


def _answer_ok(q, ans):
    a = _lower(ans.strip())
    want = _lower(q["want"])
    if a == want:
        return True
    if q["kind"] == "case":
        aliases = {"nom": {"nom", "nominative", "nominativ", "yalın"},
                   "dat": {"dat", "dative", "dativ", "yönelme", "-e"},
                   "abl": {"abl", "ablative", "ablativ", "ayrılma",
                           "-den", "-dan"}}
        return a in aliases.get(q["want"], set())
    return False


def anki_rows(level=None, kind="all"):
    rows = []
    postps = [p for p in DATA["postpositions"]
              if level is None or p["level"] == level]
    nouns = [v for v in DATA["nouns"]
             if level is None or v["level"] == level]
    if kind in ("postpositions", "all"):
        for p in sorted(postps, key=lambda x: x["postp"]):
            case_fa = {"nom": "Nominative (اسم ساده)",
                       "dat": "Dative (-e)",
                       "abl": "Ablative (-den)"}[p["case"]]
            rows.append(("«%s» (%s) چه حالتی می‌خواهد؟"
                         % (p["postp"], p["fa"]),
                         "%s. مثال: %s — %s"
                         % (case_fa, p["ex"], p["ex_fa"])))
            rows.append(("«%s» یعنی چه؟" % p["postp"],
                         "%s — %s. مثال: %s"
                         % (p["fa"], p["en"], p["ex"])))
        # kadar's second sense gets its own card.
        rows.append(("«kadar» در معنی «تا» چه حالتی می‌خواهد؟",
                     "Dative (-e): «sabaha kadar» (تا صبح)، "
                     "«eve kadar» (تا خانه). مقایسه با اسم ساده است: "
                     "«ev kadar» (به اندازهٔ خانه)."))
    if kind in ("pronouns", "all"):
        pron_postps = [p for p in postps if p["pronoun"] is not None]
        for person in sorted(PRONOUNS):
            for p in sorted(pron_postps, key=lambda x: x["postp"]):
                want = pronoun_form(person, p["postp"])
                rows.append(("___ %s — ضمیر «%s» (%s)؟"
                             % (p["postp"], person,
                                PRONOUNS[person]["fa"]),
                             "%s %s — %s"
                             % (want, p["postp"], p["fa"])))
    if kind in ("nouns", "all"):
        samples = [("için", "nom"), ("göre", "dat"), ("sonra", "abl")]
        for v in sorted(nouns, key=lambda x: x["tr"]):
            for postp, case in samples:
                want = noun_case_form(v["tr"], case)
                rows.append(("«%s» (%s) + «%s»؟"
                             % (v["tr"], v["fa"], postp),
                             "%s %s — %s"
                             % (want, postp, POSTPS[postp]["fa"])))
    if kind in ("ile", "all"):
        for v in sorted(nouns, key=lambda x: x["tr"]):
            want = ile_form(v["tr"])
            rows.append(("«%s» (%s) + پسوند -le/-la؟"
                         % (v["tr"], v["fa"]),
                         "%s — با/به‌وسیلهٔ %s" % (want, v["fa"])))
    if kind in ("time", "all"):
        for w in DATA["time_words"] + DATA["weekdays"] + DATA["months"] \
                + DATA["numbers"]:
            want = noun_case_form(w["tr"], "dat")
            rows.append(("«%s» (%s) + «kadar» در معنی «تا»؟"
                         % (w["tr"], w["fa"]),
                         "%s kadar — تا %s" % (want, w["fa"])))
        for w in DATA["time_words"]:
            for postp, case in (("sonra", "abl"), ("önce", "abl"),
                                ("beri", "abl")):
                want = noun_case_form(w["tr"], case)
                rows.append(("«%s» (%s) + «%s»؟"
                             % (w["tr"], w["fa"], postp),
                             "%s %s — %s"
                             % (want, postp, POSTPS[postp]["fa"])))
    if kind in ("verbs", "all"):
        for v in sorted(VERBS, key=lambda x: x["inf"]):
            stem = v["stem"]
            lv = _last_vowel(stem)
            d = "t" if stem[-1] in VOICELESS else "d"
            i = _four(lv)
            dikten = stem + d + i + "k" + "t" + _two(i) + "n"
            a = _two(lv)
            meden = stem + "m" + a + "d" + _two(a) + "n"
            rows.append(("بعد از فعل «%s» (%s)، «sonra» چه شکلی می‌گیرد؟"
                         % (v["inf"], v["fa"]),
                         "%s sonra — بعد از %s" % (dikten, v["fa"])))
            rows.append(("بعد از فعل «%s» (%s)، «önce» چه شکلی می‌گیرد؟"
                         % (v["inf"], v["fa"]),
                         "%s önce — قبل از %s" % (meden, v["fa"])))
    # Time words are also in the noun list, so the combined export
    # can contain the same card twice — drop exact duplicates.
    return list(dict.fromkeys(rows))


# ---------------------------------------------------------------- CLI

def _print_lookup(name, as_json=False):
    p = POSTPS.get(name)
    if p is None:
        print("«%s» در فهرست ۳۰ حرف اضافه نیست." % name, file=sys.stderr)
        sug = suggest_postp(name)
        if sug:
            print("شاید منظورتان این‌هاست: %s" % ", ".join(sug),
                  file=sys.stderr)
        return 1
    if as_json:
        print(json.dumps(p, ensure_ascii=False, indent=2))
        return 0
    case_fa = {"nom": "Nominative (اسم ساده)",
               "dat": "Dative (-e)",
               "abl": "Ablative (-den)"}[p["case"]]
    print("%s — %s — %s" % (p["postp"], case_fa, p["fa"]))
    print("  مثال: %s — %s" % (p["ex"], p["ex_fa"]))
    if p.get("also_case"):
        print("  معنی دوم: «تا» با حالت Dative: %s" % p["also_fa"])
    if p["pronoun"]:
        forms = ", ".join("%s %s" % (pronoun_form(person, p["postp"]),
                                     p["postp"])
                          for person in ("ben", "sen", "o", "biz",
                                         "siz", "onlar"))
        print("  با ضمیر: %s" % forms)
    else:
        print("  با ضمیر به کار نمی‌رود (فقط اسم).")
    if p.get("notes"):
        print("  نکته: %s" % p["notes"])
    return 0


def _print_pron(person, postp, as_json=False):
    if person not in PRONOUNS:
        print("ضمیر «%s» شناخته‌شده نیست (ben, sen, o, biz, siz, onlar, kim, bu, şu)."
              % person, file=sys.stderr)
        return 2
    if postp not in POSTPS:
        print("«%s» در فهرست حرف‌های اضافه نیست." % postp, file=sys.stderr)
        return 1
    if POSTPS[postp]["pronoun"] is None:
        print("«%s» با ضمیر به کار نمی‌رود؛ فقط با اسم می‌آید."
              % postp, file=sys.stderr)
        return 1
    want = pronoun_form(person, postp)
    if as_json:
        print(json.dumps({"person": person, "postposition": postp,
                          "form": want + " " + postp,
                          "pronoun": want},
                         ensure_ascii=False, indent=2))
        return 0
    print("%s %s" % (want, postp))
    print("  (%s + %s)" % (PRONOUNS[person]["fa"], POSTPS[postp]["fa"]))
    return 0


def _print_ile(word, as_json=False):
    entry = ALL_WORDS.get(word)
    if entry is None:
        print("«%s» در فهرست کلمات نیست." % word, file=sys.stderr)
        return 1
    form = ile_form(entry)
    if as_json:
        print(json.dumps({"word": word, "ile": form,
                          "separate": word + " ile"},
                         ensure_ascii=False, indent=2))
        return 0
    print("%s — یا جدا: %s ile" % (form, word))
    print("  (%s — با/به‌وسیلهٔ %s)" % (form, entry["fa"]))
    return 0


def _print_case(word, postp, as_json=False):
    entry = ALL_WORDS.get(word)
    if entry is None:
        print("«%s» در فهرست کلمات نیست." % word, file=sys.stderr)
        return 1
    p = POSTPS.get(postp)
    if p is None:
        print("«%s» در فهرست حرف‌های اضافه نیست." % postp, file=sys.stderr)
        return 1
    want = noun_case_form(entry, p["case"])
    if as_json:
        print(json.dumps({"word": word, "postposition": postp,
                          "case": p["case"], "form": want + " " + postp},
                         ensure_ascii=False, indent=2))
        return 0
    print("%s %s" % (want, postp))
    print("  («%s» حالت %s می‌خواهد: %s)"
          % (postp, CASE_FA[p["case"]], p["fa"]))
    return 0


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    cmd = argv[0]
    args = argv[1:]
    as_json = "--json" in args
    args = [a for a in args if a != "--json"]

    if cmd == "lookup":
        if not args:
            print("usage: lookup <postposition> [--json]", file=sys.stderr)
            return 2
        return _print_lookup(args[0], as_json)

    if cmd == "pron":
        if len(args) < 2:
            print("usage: pron <person> <postposition> [--json]",
                  file=sys.stderr)
            return 2
        return _print_pron(args[0], args[1], as_json)

    if cmd == "ile":
        if not args:
            print("usage: ile <noun> [--json]", file=sys.stderr)
            return 2
        return _print_ile(args[0], as_json)

    if cmd == "case":
        if len(args) < 2:
            print("usage: case <noun> <postposition> [--json]",
                  file=sys.stderr)
            return 2
        return _print_case(args[0], args[1], as_json)

    if cmd == "check":
        if not args:
            print('usage: check "<sentence>" [--json]', file=sys.stderr)
            return 2
        sentence = " ".join(args)
        findings = check_sentence(sentence)
        if as_json:
            print(json.dumps({"sentence": sentence, "findings": findings},
                             ensure_ascii=False, indent=2))
        else:
            if not findings:
                print("✓ مشکلی پیدا نشد (یا جمله قابل تصمیم‌گیری قطعی نبود).")
            for f in findings:
                print("✗ [%s] %s" % (f["rule"], f["message"]))
                if "want" in f:
                    print("  درستش: %s" % f["want"])
        return 1 if findings else 0

    if cmd == "fix":
        if not args:
            print('usage: fix "<sentence>" [--json]', file=sys.stderr)
            return 2
        sentence = " ".join(args)
        fixed, findings = fix_sentence(sentence)
        if as_json:
            print(json.dumps({"sentence": sentence, "fixed": fixed,
                              "findings": findings},
                             ensure_ascii=False, indent=2))
        else:
            print(fixed)
            for f in findings:
                print("  [%s] %s" % (f["rule"], f["message"]))
        return 1 if findings else 0

    if cmd == "list":
        level, group = None, None
        i = 0
        while i < len(args):
            if args[i] == "--level" and i + 1 < len(args):
                level = args[i + 1]
                i += 2
            elif args[i] == "--group" and i + 1 < len(args):
                group = args[i + 1]
                i += 2
            else:
                i += 1
        if group in ("nom", "dat", "abl"):
            rows = [p for p in DATA["postpositions"]
                    if p["case"] == group
                    and (level is None or p["level"] == level)]
            for p in rows:
                print("%-12s %-28s %s" % (p["postp"],
                                          CASE_FA[p["case"]], p["fa"]))
            print("%d حرف اضافه" % len(rows))
            return 0
        rows = [p for p in sorted(DATA["postpositions"],
                                  key=lambda x: x["postp"])
                if level is None or p["level"] == level]
        for p in rows:
            print("%-12s %-4s %-28s %s" % (p["postp"], p["level"],
                                           CASE_FA[p["case"]], p["fa"]))
        print("%d حرف اضافه" % len(rows))
        return 0

    if cmd == "quiz":
        n, level, seed, answers = 5, None, None, None
        i = 0
        while i < len(args):
            if args[i] == "--n" and i + 1 < len(args):
                n = int(args[i + 1])
                i += 2
            elif args[i] == "--level" and i + 1 < len(args):
                level = args[i + 1]
                i += 2
            elif args[i] == "--seed" and i + 1 < len(args):
                seed = int(args[i + 1])
                i += 2
            elif args[i] == "--answers" and i + 1 < len(args):
                answers = args[i + 1].split(",")
                i += 2
            else:
                i += 1
        qs = quiz_questions(n, level, seed)
        score = 0
        for k, q in enumerate(qs):
            print("سؤال %d: %s" % (k + 1, q["q"]))
            if answers is not None:
                ans = answers[k].strip() if k < len(answers) else ""
                print("  پاسخ شما: %s" % ans)
            else:
                ans = input("  پاسخ: ").strip()
            if _answer_ok(q, ans):
                print("  ✓ درست!")
                score += 1
            else:
                print("  ✗ درستش: %s — %s" % (q["want"], q["explain"]))
        print("نتیجه: %d از %d" % (score, len(qs)))
        return 0 if score == len(qs) else 1

    if cmd == "anki":
        level, out, kind = None, None, "all"
        i = 0
        while i < len(args):
            if args[i] == "--level" and i + 1 < len(args):
                level = args[i + 1]
                i += 2
            elif args[i] == "--out" and i + 1 < len(args):
                out = args[i + 1]
                i += 2
            elif args[i] == "--kind" and i + 1 < len(args):
                kind = args[i + 1]
                i += 2
            else:
                i += 1
        if kind not in ("postpositions", "pronouns", "nouns", "ile",
                        "time", "verbs", "all"):
            print("kind باید یکی از این‌ها باشد: postpositions, pronouns, "
                  "nouns, ile, time, verbs, all", file=sys.stderr)
            return 2
        rows = anki_rows(level, kind)
        text = "\n".join("%s\t%s" % r for r in rows) + "\n"
        if out:
            with open(out, "w", encoding="utf-8") as f:
                f.write(text)
            print("%d کارت در %s نوشته شد." % (len(rows), out))
        else:
            sys.stdout.write(text)
        return 0

    print("دستور ناشناخته: %s" % cmd, file=sys.stderr)
    print(__doc__.strip(), file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
