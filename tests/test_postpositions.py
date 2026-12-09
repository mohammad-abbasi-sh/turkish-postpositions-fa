#!/usr/bin/env python3
"""Tests for turkish-postpositions-fa (engine + CLI).

Run: python3 -m pytest tests/test_postpositions.py -q
(or: python3 tests/test_postpositions.py)
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / "skills" / "turkish-postpositions-fa" / "scripts" / "turkish_postpositions.py"
sys.path.insert(0, str(ENGINE.parent))

import turkish_postpositions as P  # noqa: E402


def check(s):
    return P.check_sentence(s)


def fixed(s):
    return P.fix_sentence(s)[0]


def rule_of(s):
    f = check(s)
    return f[0]["rule"] if f else None


CLEAN = [
    "Ben senin için geldim.",
    "Bana göre bu film çok güzel.",
    "Benden sonra gel.",
    "Dersten sonra eve gittim.",
    "Sabahtan beri çalışıyorum.",
    "Üç gün önce geldim.",
    "İki saat sonra gel.",
    "Sabaha kadar çalıştım.",
    "Saat beşe kadar bekledim.",
    "İki saat kadar bekledim.",
    "Beş kadar elma aldım.",
    "Benimle gel.",
    "Onlar için bir hediye aldım.",
    "Onlar gibi konuşuyor.",
    "Onlar kadar uzun.",
    "Ev kadar büyük.",
    "Eve kadar yürüdük.",
    "Kitapla yazdım.",
    "Arabayla gittim.",
    "Suyla yıka.",
    "Matarayı suyla doldur.",
    "Evle geldim.",
    "Gelmiş gibi davrandı.",
    "Türkçe öğrenmek için geldim.",
    "Sonra gel.",
    "Önce kahvaltı yaptım.",
    "Geldikten sonra eve gittim.",
    "Gelmeden önce ara.",
    "Yağmurdan dolayı gelemedim.",
    "Senden başka kimse yok.",
    "Benden yana bir sorun yok.",
    "Sabahtan bu yana çalışıyorum.",
    "Ondan dolayı geç kaldım.",
    "Buna göre doğru.",
    "Bunun için geldim.",
    "Kitap hakkında konuştuk.",
    "Ali tarafından yazıldı.",
    "Ders sırasında telefon çaldı.",
    "Yarın itibarıyla tatil.",
    "Ona karşı nazik ol.",
    "Yağmura rağmen çıktık.",
    "Eve doğru yürüdük.",
    "Bu konuya dair bir fikrim var.",
    "Sabaha dek uyumadım.",
    "Benim kadar hızlısın.",
    "Bana kadar geldi.",
    "Evi için para biriktiriyorum.",
    "Evi gibi bir ev istiyorum.",
    "Çiçekleri sula.",
    "Annem gelmem için para verdi.",
    "Kiminle gittin?",
    "Onlarla gittim.",
]


class TestData(unittest.TestCase):
    def test_postposition_counts(self):
        from collections import Counter
        c = Counter(p["case"] for p in P.DATA["postpositions"])
        self.assertEqual(c["nom"], 14)
        self.assertEqual(c["dat"], 8)
        self.assertEqual(c["abl"], 8)
        self.assertEqual(len(P.DATA["postpositions"]), 30)

    def test_noun_count(self):
        self.assertEqual(len(P.DATA["nouns"]), 156)

    def test_verb_count(self):
        self.assertEqual(len(P.VERBS), 46)

    def test_every_postposition_has_example(self):
        for p in P.DATA["postpositions"]:
            self.assertTrue(p["ex"].endswith((".", "?", "!")), p)
            self.assertTrue(p["ex_fa"], p)
            self.assertIn(p["level"], ("A1", "A2", "B1"))
            self.assertIn(p["case"], ("nom", "dat", "abl"))
            self.assertIn(p["pronoun"], ("gen", "dat", "abl", None))

    def test_kadar_has_two_senses(self):
        k = P.POSTPS["kadar"]
        self.assertEqual(k["case"], "nom")
        self.assertEqual(k["also_case"], "dat")
        self.assertIn("Sabaha kadar", k["also_fa"])

    def test_noun_only_postpositions(self):
        for name in ("boyunca", "vasıtasıyla", "itibarıyla", "bakımından",
                     "amacıyla", "sırasında", "esnasında"):
            self.assertIsNone(P.POSTPS[name]["pronoun"], name)

    def test_possessive_type_postpositions(self):
        for name in ("hakkında", "yüzünden", "tarafından"):
            self.assertEqual(P.POSTPS[name]["case"], "nom")
            self.assertEqual(P.POSTPS[name]["pronoun"], "gen")

    def test_pronoun_table_complete(self):
        for person in ("ben", "sen", "o", "biz", "siz", "onlar",
                       "kim", "bu", "şu"):
            forms = P.PRONOUNS[person]
            for case in ("nom", "acc", "dat", "loc", "abl", "gen", "ile"):
                self.assertTrue(forms[case], (person, case))

    def test_pronoun_forms_spot(self):
        self.assertEqual(P.PRONOUNS["ben"]["dat"], "bana")
        self.assertEqual(P.PRONOUNS["ben"]["abl"], "benden")
        self.assertEqual(P.PRONOUNS["ben"]["gen"], "benim")
        self.assertEqual(P.PRONOUNS["ben"]["ile"], "benimle")
        self.assertEqual(P.PRONOUNS["onlar"]["ile"], "onlarla")
        self.assertEqual(P.PRONOUNS["kim"]["gen"], "kimin")
        self.assertEqual(P.PRONOUNS["bu"]["abl"], "bundan")

    def test_no_duplicate_nouns(self):
        trs = [n["tr"] for n in P.DATA["nouns"]]
        self.assertEqual(len(trs), len(set(trs)))


class TestForms(unittest.TestCase):
    def test_dative(self):
        self.assertEqual(P.noun_case_form("ev", "dat"), "eve")
        self.assertEqual(P.noun_case_form("araba", "dat"), "arabaya")
        self.assertEqual(P.noun_case_form("kitap", "dat"), "kitaba")
        self.assertEqual(P.noun_case_form("ağaç", "dat"), "ağaca")

    def test_ablative(self):
        self.assertEqual(P.noun_case_form("ev", "abl"), "evden")
        self.assertEqual(P.noun_case_form("kitap", "abl"), "kitaptan")
        self.assertEqual(P.noun_case_form("araba", "abl"), "arabadan")
        self.assertEqual(P.noun_case_form("okul", "abl"), "okuldan")

    def test_accusative(self):
        self.assertEqual(P.noun_case_form("ev", "acc"), "evi")
        self.assertEqual(P.noun_case_form("kitap", "acc"), "kitabı")
        self.assertEqual(P.noun_case_form("araba", "acc"), "arabayı")

    def test_genitive(self):
        self.assertEqual(P.noun_case_form("ev", "gen"), "evin")
        self.assertEqual(P.noun_case_form("kitap", "gen"), "kitabın")
        self.assertEqual(P.noun_case_form("araba", "gen"), "arabanın")

    def test_locative(self):
        self.assertEqual(P.noun_case_form("ev", "loc"), "evde")
        self.assertEqual(P.noun_case_form("kitap", "loc"), "kitapta")
        self.assertEqual(P.noun_case_form("saat", "loc"), "saatte")

    def test_drop_nouns(self):
        self.assertEqual(P.noun_case_form("şehir", "acc"), "şehri")
        self.assertEqual(P.noun_case_form("vakit", "acc"), "vakti")
        self.assertEqual(P.noun_case_form("resim", "acc"), "resmi")
        self.assertEqual(P.noun_case_form("isim", "acc"), "ismi")
        # consonant suffixes keep the full stem
        self.assertEqual(P.noun_case_form("şehir", "loc"), "şehirde")
        self.assertEqual(P.noun_case_form("vakit", "abl"), "vakitten")

    def test_front_harmony_loanwords(self):
        self.assertEqual(P.noun_case_form("saat", "acc"), "saati")
        self.assertEqual(P.noun_case_form("saat", "dat"), "saate")
        self.assertEqual(P.noun_case_form("saat", "gen"), "saatin")
        self.assertEqual(P.noun_case_form("dikkat", "acc"), "dikkati")
        # hayat is back-harmony, not front
        self.assertEqual(P.noun_case_form("hayat", "acc"), "hayatı")
        self.assertEqual(P.noun_case_form("hayat", "loc"), "hayatta")

    def test_su_special(self):
        self.assertEqual(P.noun_case_form("su", "acc"), "suyu")
        self.assertEqual(P.noun_case_form("su", "dat"), "suya")
        self.assertEqual(P.noun_case_form("su", "gen"), "suyun")
        self.assertEqual(P.noun_case_form("su", "loc"), "suda")
        self.assertEqual(P.noun_case_form("su", "abl"), "sudan")

    def test_proper_nouns(self):
        self.assertEqual(P.noun_case_form("İstanbul", "dat"), "İstanbul'a")
        self.assertEqual(P.noun_case_form("Ankara", "dat"), "Ankara'ya")
        self.assertEqual(P.noun_case_form("Ali", "acc"), "Ali'yi")
        self.assertEqual(P.noun_case_form("Türkiye", "abl"), "Türkiye'den")
        self.assertEqual(P.noun_case_form("Ayşe", "gen"), "Ayşe'nin")

    def test_plural_forms(self):
        self.assertEqual(P.noun_case_form("ev", "dat", plural=True),
                         "evlere")
        self.assertEqual(P.noun_case_form("kitap", "abl", plural=True),
                         "kitaplardan")
        self.assertEqual(P.noun_case_form("araba", "acc", plural=True),
                         "arabaları")

    def test_ile_forms(self):
        self.assertEqual(P.ile_form("ev"), "evle")
        self.assertEqual(P.ile_form("kitap"), "kitapla")
        self.assertEqual(P.ile_form("araba"), "arabayla")
        self.assertEqual(P.ile_form("su"), "suyla")
        self.assertEqual(P.ile_form("İstanbul"), "İstanbul'la")
        self.assertEqual(P.ile_form("Ali"), "Ali'yle")
        self.assertEqual(P.ile_form("ev", plural=True), "evlerle")

    def test_verb_finite_forms(self):
        forms = P._verb_forms({"inf": "gelmek", "stem": "gel",
                               "fa": "x", "level": "A1"})
        self.assertEqual(forms["geldi"], "past")
        self.assertEqual(forms["geliyor"], "pres")
        self.assertEqual(forms["gelmiş"], "mis")
        self.assertEqual(forms["gelmeden"], "meden")
        self.assertEqual(forms["geldikten"], "dikten")
        forms = P._verb_forms({"inf": "gitmek", "stem": "git",
                               "fa": "x", "level": "A1",
                               "yor_stem": "gid"})
        self.assertEqual(forms["gitti"], "past")
        self.assertEqual(forms["gidiyor"], "pres")
        self.assertEqual(forms["gittikten"], "dikten")
        forms = P._verb_forms({"inf": "yemek", "stem": "ye",
                               "fa": "x", "level": "A1",
                               "yor_stem": "yi"})
        self.assertEqual(forms["yedi"], "past")
        self.assertEqual(forms["yiyor"], "pres")
        self.assertEqual(forms["yedikten"], "dikten")


class TestPronounForms(unittest.TestCase):
    def test_genitive_group(self):
        for person, want in (("ben", "benim"), ("sen", "senin"),
                             ("o", "onun"), ("biz", "bizim"),
                             ("siz", "sizin"), ("kim", "kimin"),
                             ("bu", "bunun")):
            self.assertEqual(P.pronoun_form(person, "için"), want)
            self.assertEqual(P.pronoun_form(person, "gibi"), want)
            self.assertEqual(P.pronoun_form(person, "hakkında"), want)

    def test_onlar_exception(self):
        self.assertEqual(P.pronoun_form("onlar", "için"), "onlar")
        self.assertEqual(P.pronoun_form("onlar", "gibi"), "onlar")
        self.assertEqual(P.pronoun_form("onlar", "kadar"), "onlar")
        self.assertEqual(P.pronoun_form("onlar", "hakkında"), "onlar")
        self.assertEqual(P.pronoun_form("onlar", "yüzünden"), "onlar")
        self.assertEqual(P.pronoun_form("onlar", "tarafından"), "onlar")
        self.assertEqual(P.pronoun_form("onlar", "ile"), "onlarla")

    def test_dative_group(self):
        for person, want in (("ben", "bana"), ("sen", "sana"),
                             ("o", "ona"), ("biz", "bize"),
                             ("siz", "size"), ("onlar", "onlara"),
                             ("kim", "kime"), ("bu", "buna")):
            self.assertEqual(P.pronoun_form(person, "göre"), want)
            self.assertEqual(P.pronoun_form(person, "rağmen"), want)
            self.assertEqual(P.pronoun_form(person, "doğru"), want)

    def test_ablative_group(self):
        for person, want in (("ben", "benden"), ("sen", "senden"),
                             ("o", "ondan"), ("biz", "bizden"),
                             ("siz", "sizden"), ("onlar", "onlardan"),
                             ("kim", "kimden"), ("bu", "bundan")):
            self.assertEqual(P.pronoun_form(person, "sonra"), want)
            self.assertEqual(P.pronoun_form(person, "önce"), want)
            self.assertEqual(P.pronoun_form(person, "beri"), want)

    def test_ile_pronouns(self):
        for person, want in (("ben", "benimle"), ("sen", "seninle"),
                             ("o", "onunla"), ("biz", "bizimle"),
                             ("siz", "sizinle"), ("kim", "kiminle"),
                             ("bu", "bununla")):
            self.assertEqual(P.pronoun_form(person, "ile"), want)

    def test_noun_only_postposition_raises(self):
        with self.assertRaises(ValueError):
            P.pronoun_form("ben", "boyunca")
        with self.assertRaises(ValueError):
            P.pronoun_form("ben", "sırasında")

    def test_unknown_postposition_raises(self):
        with self.assertRaises(ValueError):
            P.pronoun_form("ben", "yok")


class TestCheckClean(unittest.TestCase):
    def test_all_clean_sentences(self):
        for s in CLEAN:
            with self.subTest(sentence=s):
                self.assertEqual(check(s), [], s)

    def test_clean_pronoun_matrix(self):
        for person in P.PRONOUNS:
            for postp, _ in (("için", "gen"), ("gibi", "gen"),
                             ("hakkında", "gen"), ("göre", "dat"),
                             ("rağmen", "dat"), ("karşı", "dat"),
                             ("doğru", "dat"), ("sonra", "abl"),
                             ("önce", "abl"), ("beri", "abl"),
                             ("başka", "abl"), ("dolayı", "abl")):
                want = P.pronoun_form(person, postp)
                s = "%s %s geldim." % (want, postp)
                with self.subTest(sentence=s):
                    self.assertEqual(check(s), [], s)

    def test_clean_ile_pronouns(self):
        for person in P.PRONOUNS:
            want = P.PRONOUNS[person]["ile"]
            s = "%s geldim." % want
            with self.subTest(sentence=s):
                self.assertEqual(check(s), [], s)


class TestCheckFlag(unittest.TestCase):
    def test_tpp01_genitive_group(self):
        self.assertEqual(rule_of("Ben için geldim."), "TPP-01")
        self.assertEqual(fixed("Ben için geldim."), "Benim için geldim.")
        self.assertEqual(rule_of("Bana için geldim."), "TPP-01")
        self.assertEqual(rule_of("Benden gibi koştum."), "TPP-01")
        self.assertEqual(fixed("Benden gibi koştum."),
                         "Benim gibi koştum.")
        self.assertEqual(rule_of("Sana hakkında konuştuk."), "TPP-01")
        self.assertEqual(fixed("Sana hakkında konuştuk."),
                         "Senin hakkında konuştuk.")

    def test_tpp01_onlar_exception(self):
        self.assertEqual(rule_of("Onların için aldım."), "TPP-01")
        self.assertEqual(fixed("Onların için aldım."),
                         "Onlar için aldım.")
        self.assertEqual(rule_of("Onların gibi konuşuyor."), "TPP-01")
        self.assertEqual(fixed("Onların gibi konuşuyor."),
                         "Onlar gibi konuşuyor.")

    def test_tpp01_dative_group(self):
        self.assertEqual(rule_of("Benim göre bu doğru."), "TPP-01")
        self.assertEqual(fixed("Benim göre bu doğru."),
                         "Bana göre bu doğru.")
        self.assertEqual(rule_of("Benden göre bu doğru."), "TPP-01")
        self.assertEqual(rule_of("Ben rağmen geldim."), "TPP-01")
        self.assertEqual(fixed("Ben rağmen geldim."),
                         "Bana rağmen geldim.")
        self.assertEqual(rule_of("Benim doğru yürüdük."), "TPP-01")

    def test_tpp01_ablative_group(self):
        self.assertEqual(rule_of("Ben sonra gel."), "TPP-01")
        self.assertEqual(fixed("Ben sonra gel."), "Benden sonra gel.")
        self.assertEqual(rule_of("Benim sonra gel."), "TPP-01")
        self.assertEqual(rule_of("Bana önce kahvaltı yaptım."), "TPP-01")
        self.assertEqual(fixed("Bana önce kahvaltı yaptım."),
                         "Benden önce kahvaltı yaptım.")
        self.assertEqual(rule_of("Ben beri çalışıyorum."), "TPP-01")
        self.assertEqual(rule_of("Ben başka kimse yok."), "TPP-01")
        self.assertEqual(fixed("Ben başka kimse yok."),
                         "Benden başka kimse yok.")

    def test_tpp01_ile_pronoun(self):
        self.assertEqual(rule_of("Ben ile geldim."), "TPP-01")
        self.assertEqual(fixed("Ben ile geldim."), "Benimle geldim.")
        self.assertEqual(rule_of("Bana ile geldim."), "TPP-01")
        self.assertEqual(fixed("Bana ile geldim."), "Benimle geldim.")
        # Genitive + separate "ile" is correct, as is the attached form.
        self.assertEqual(check("Benim ile geldim."), [])
        self.assertEqual(check("Benimle geldim."), [])

    def test_tpp01_kadar_ambiguous(self):
        # kadar with a wrong pronoun case: both senses are possible,
        # so the finding has a message but no auto-fix.
        f = check("Benden kadar hızlısın.")
        self.assertEqual(f[0]["rule"], "TPP-01")
        self.assertNotIn("want", f[0])
        self.assertIn("benim kadar", f[0]["message"])
        self.assertIn("bana kadar", f[0]["message"])
        # ... but the two correct forms are clean.
        self.assertEqual(check("Benim kadar hızlısın."), [])
        self.assertEqual(check("Bana kadar geldi."), [])
        self.assertEqual(check("Onlar kadar uzun."), [])

    def test_tpp02_nominative_group(self):
        self.assertEqual(rule_of("Eve için geldim."), "TPP-02")
        self.assertEqual(fixed("Eve için geldim."), "Ev için geldim.")
        self.assertEqual(rule_of("Evden gibi koştum."), "TPP-02")
        self.assertEqual(fixed("Evden gibi koştum."), "Ev gibi koştum.")
        self.assertEqual(rule_of("Evde için geldim."), "TPP-02")
        self.assertEqual(rule_of("Kitaba ile yazdım."), "TPP-02")
        self.assertEqual(fixed("Kitaba ile yazdım."), "Kitap ile yazdım.")

    def test_tpp03_dative_group(self):
        self.assertEqual(rule_of("Ev göre bu doğru."), "TPP-03")
        self.assertEqual(fixed("Ev göre bu doğru."), "Eve göre bu doğru.")
        self.assertEqual(rule_of("Evden doğru yürüdük."), "TPP-03")
        self.assertEqual(fixed("Evden doğru yürüdük."),
                         "Eve doğru yürüdük.")
        self.assertEqual(rule_of("Evde rağmen geldim."), "TPP-03")
        self.assertEqual(rule_of("Kitap karşı oynadık."), "TPP-03")
        self.assertEqual(fixed("Kitap karşı oynadık."),
                         "Kitaba karşı oynadık.")

    def test_tpp04_ablative_group(self):
        self.assertEqual(rule_of("Ders sonra geldim."), "TPP-04")
        self.assertEqual(fixed("Ders sonra geldim."),
                         "Dersten sonra geldim.")
        self.assertEqual(rule_of("Derse önce kahvaltı yaptım."), "TPP-04")
        self.assertEqual(fixed("Derse önce kahvaltı yaptım."),
                         "Dersten önce kahvaltı yaptım.")
        self.assertEqual(rule_of("Sabah beri çalışıyorum."), "TPP-04")
        self.assertEqual(fixed("Sabah beri çalışıyorum."),
                         "Sabahtan beri çalışıyorum.")
        self.assertEqual(rule_of("Yarın itibaren tatil."), "TPP-04")
        self.assertEqual(rule_of("Ev başka kimse yok."), "TPP-04")
        self.assertEqual(fixed("Ev başka kimse yok."),
                         "Evden başka kimse yok.")

    def test_tpp05_ile_suffix(self):
        self.assertEqual(rule_of("Kitaple yazdım."), "TPP-05")
        self.assertEqual(fixed("Kitaple yazdım."), "Kitapla yazdım.")
        self.assertEqual(rule_of("Arabala gittim."), "TPP-05")
        self.assertEqual(fixed("Arabala gittim."), "Arabayla gittim.")
        self.assertEqual(rule_of("Evla geldim."), "TPP-05")
        self.assertEqual(fixed("Evla geldim."), "Evle geldim.")
        self.assertEqual(rule_of("Evlerla geldik."), "TPP-05")
        self.assertEqual(fixed("Evlerla geldik."), "Evlerle geldik.")
        self.assertEqual(rule_of("Benle gel."), "TPP-05")
        self.assertEqual(fixed("Benle gel."), "Benimle gel.")
        self.assertEqual(rule_of("Senle konuşuyorum."), "TPP-05")

    def test_tpp06_kadar_until(self):
        self.assertEqual(rule_of("Sabah kadar çalıştım."), "TPP-06")
        self.assertEqual(fixed("Sabah kadar çalıştım."),
                         "Sabaha kadar çalıştım.")
        self.assertEqual(rule_of("Saat beş kadar bekledim."), "TPP-06")
        self.assertEqual(fixed("Saat beş kadar bekledim."),
                         "Saat beşe kadar bekledim.")
        self.assertEqual(rule_of("Yarın kadar bekle."), "TPP-06")
        self.assertEqual(fixed("Yarın kadar bekle."),
                         "Yarına kadar bekle.")
        self.assertEqual(rule_of("Pazartesi kadar bekle."), "TPP-06")
        self.assertEqual(fixed("Pazartesi kadar bekle."),
                         "Pazartesi'ye kadar bekle.")

    def test_tpp07_possessive_type(self):
        self.assertEqual(rule_of("Eve hakkında konuştuk."), "TPP-07")
        self.assertEqual(fixed("Eve hakkında konuştuk."),
                         "Ev hakkında konuştuk.")
        self.assertEqual(rule_of("Kitaba yüzünden geç kaldık."), "TPP-07")
        self.assertEqual(fixed("Kitaba yüzünden geç kaldık."),
                         "Kitap yüzünden geç kaldık.")
        self.assertEqual(rule_of("Evden tarafından yazıldı."), "TPP-07")
        self.assertEqual(fixed("Evden tarafından yazıldı."),
                         "Ev tarafından yazıldı.")

    def test_tpp08_kadar_ambiguous(self):
        f = check("Evden kadar yürüdük.")
        self.assertEqual(f[0]["rule"], "TPP-08")
        self.assertNotIn("want", f[0])
        self.assertIn("ev kadar", f[0]["message"])
        self.assertIn("eve kadar", f[0]["message"])
        f = check("Evde kadar bekledim.")
        self.assertEqual(f[0]["rule"], "TPP-08")

    def test_tpp09_verb_sonra_once(self):
        self.assertEqual(rule_of("Geldi sonra eve gittim."), "TPP-09")
        self.assertEqual(fixed("Geldi sonra eve gittim."),
                         "Geldikten sonra eve gittim.")
        self.assertEqual(rule_of("Geldi önce ara."), "TPP-09")
        self.assertEqual(fixed("Geldi önce ara."),
                         "Gelmeden önce ara.")
        self.assertEqual(rule_of("Okuyor sonra gel."), "TPP-09")
        self.assertEqual(fixed("Okuyor sonra gel."),
                         "Okuduktan sonra gel.")
        self.assertEqual(rule_of("Yaptı önce düşün."), "TPP-09")
        self.assertEqual(fixed("Yaptı önce düşün."),
                         "Yapmadan önce düşün.")
        self.assertEqual(rule_of("Gitti sonra ara."), "TPP-09")
        self.assertEqual(fixed("Gitti sonra ara."),
                         "Gittikten sonra ara.")
        self.assertEqual(rule_of("İçti önce yıka."), "TPP-09")
        self.assertEqual(fixed("İçti önce yıka."),
                         "İçmeden önce yıka.")

    def test_tpp09_yedi_ambiguous(self):
        # "yedi" is both the number seven and the past of yemek:
        # message only, no auto-fix.
        f = check("Yedi önce yıka.")
        self.assertEqual(f[0]["rule"], "TPP-09")
        self.assertNotIn("want", f[0])
        self.assertIn("yediden önce", f[0]["message"])
        self.assertIn("yemeden önce", f[0]["message"])


class TestCheckGuards(unittest.TestCase):
    def test_possessive_reading_not_flagged(self):
        # "evi için" = for his house (possessive) — correct.
        self.assertEqual(check("Evi için para biriktiriyorum."), [])
        self.assertEqual(check("Evi gibi bir ev istiyorum."), [])
        self.assertEqual(check("Kitabı kadar büyük."), [])

    def test_accusative_before_dative_is_message_only(self):
        # "evi göre" is wrong either way, but the fix depends on
        # whether "evi" is possessive — so no auto-fix.
        f = check("Evi göre bu doğru.")
        self.assertEqual(f[0]["rule"], "TPP-03")
        self.assertNotIn("want", f[0])
        self.assertIn("eve göre", f[0]["message"])
        self.assertIn("evine göre", f[0]["message"])

    def test_bare_adverbs_not_flagged(self):
        self.assertEqual(check("Sonra gel."), [])
        self.assertEqual(check("Önce kahvaltı yaptım."), [])
        self.assertEqual(check("Sonra eve gittim."), [])

    def test_gibi_as_if_not_flagged(self):
        self.assertEqual(check("Gelmiş gibi davrandı."), [])
        self.assertEqual(check("Yapıyor gibi görünüyor."), [])

    def test_icin_infinitive_not_flagged(self):
        self.assertEqual(check("Türkçe öğrenmek için geldim."), [])
        self.assertEqual(check("Annem gelmem için para verdi."), [])

    def test_measure_phrase_not_flagged(self):
        self.assertEqual(check("İki saat kadar bekledim."), [])
        self.assertEqual(check("Beş kadar elma aldım."), [])
        self.assertEqual(check("Üç gün önce geldim."), [])
        self.assertEqual(check("İki saat sonra gel."), [])

    def test_quoted_text_not_flagged(self):
        self.assertEqual(
            check("Öğretmen «Ben için geldim» dedi."), [])

    def test_unknown_words_not_flagged(self):
        self.assertEqual(check("Zartzur için geldim."), [])
        self.assertEqual(check("Blabla göre bu doğru."), [])

    def test_sula_imperative_not_flagged(self):
        self.assertEqual(check("Çiçekleri sula."), [])

    def test_bu_yana_fixed_phrase(self):
        self.assertEqual(
            check("Sabahtan bu yana çalışıyorum."), [])

    def test_predicate_dogru_baska_not_flagged(self):
        # "doğru" and "başka" are also predicate adjectives.
        self.assertEqual(check("Bu doğru."), [])
        self.assertEqual(check("Bu doğru değil."), [])
        self.assertEqual(check("Bu doğru mu?"), [])
        self.assertEqual(check("Bu doğru yol."), [])
        self.assertEqual(check("Bu başka."), [])
        self.assertEqual(check("Bu başka bir şey."), [])
        self.assertEqual(check("O doğru."), [])
        # ... but with a verb after, the postposition reading wins.
        self.assertEqual(rule_of("Bu doğru yürü."), "TPP-01")
        self.assertEqual(fixed("Bu doğru yürü."), "Buna doğru yürü.")

    def test_sentence_initial_capitalization(self):
        self.assertEqual(fixed("Ben için geldim."),
                         "Benim için geldim.")
        self.assertEqual(fixed("Kitaple yazdım."), "Kitapla yazdım.")
        self.assertEqual(fixed("İstanbul göre güzel."), 
                         "İstanbul'a göre güzel.")

    def test_too_short_sentence(self):
        f = check("Merhaba")
        self.assertEqual(f[0]["error"], "usage")


class TestFix(unittest.TestCase):
    def test_fix_round_trip_clean(self):
        for s in CLEAN:
            with self.subTest(sentence=s):
                fixed_s, findings = P.fix_sentence(s)
                self.assertEqual(fixed_s, s)
                self.assertEqual(findings, [])

    def test_fix_round_trip_wrong(self):
        cases = [
            ("Ben için geldim.", "Benim için geldim."),
            ("Ev göre bu doğru.", "Eve göre bu doğru."),
            ("Ders sonra geldim.", "Dersten sonra geldim."),
            ("Kitaple yazdım.", "Kitapla yazdım."),
            ("Sabah kadar çalıştım.", "Sabaha kadar çalıştım."),
            ("Geldi sonra eve gittim.", "Geldikten sonra eve gittim."),
        ]
        for wrong, want in cases:
            with self.subTest(sentence=wrong):
                fixed_s, _ = P.fix_sentence(wrong)
                self.assertEqual(fixed_s, want)
                self.assertEqual(check(fixed_s), [])

    def test_fix_stops_at_ambiguous(self):
        fixed_s, findings = P.fix_sentence("Evden kadar yürüdük.")
        self.assertEqual(fixed_s, "Evden kadar yürüdük.")
        self.assertEqual(findings[0]["rule"], "TPP-08")
        fixed_s, findings = P.fix_sentence("Benden kadar hızlısın.")
        self.assertEqual(fixed_s, "Benden kadar hızlısın.")
        self.assertEqual(findings[0]["rule"], "TPP-01")


class TestQuiz(unittest.TestCase):
    def test_seeded_reproducible(self):
        a = P.quiz_questions(5, seed=42)
        b = P.quiz_questions(5, seed=42)
        self.assertEqual(a, b)

    def test_all_kinds_valid(self):
        qs = P.quiz_questions(50, seed=7)
        kinds = {q["kind"] for q in qs}
        self.assertEqual(kinds, {"case", "pronoun", "ile", "kadar",
                                 "verbs"})
        for q in qs:
            self.assertTrue(q["want"], q)
            self.assertTrue(q["explain"], q)

    def test_answer_checking(self):
        q = {"kind": "case", "want": "dat"}
        self.assertTrue(P._answer_ok(q, "dat"))
        self.assertTrue(P._answer_ok(q, "dative"))
        self.assertTrue(P._answer_ok(q, "Dative"))
        self.assertFalse(P._answer_ok(q, "abl"))
        q = {"kind": "pronoun", "want": "benim"}
        self.assertTrue(P._answer_ok(q, "benim"))
        self.assertTrue(P._answer_ok(q, "Benim"))
        self.assertFalse(P._answer_ok(q, "bana"))

    def test_level_filter(self):
        qs = P.quiz_questions(20, level="A1", seed=3)
        for q in qs:
            if q["kind"] in ("case", "pronoun", "ile"):
                self.assertTrue(q["want"], q)


class TestAnki(unittest.TestCase):
    def test_total_over_1000(self):
        rows = P.anki_rows()
        self.assertGreaterEqual(len(rows), 1000)

    def test_kind_counts(self):
        self.assertEqual(len(P.anki_rows(kind="postpositions")), 61)
        self.assertEqual(len(P.anki_rows(kind="pronouns")), 207)
        self.assertEqual(len(P.anki_rows(kind="nouns")), 468)
        self.assertEqual(len(P.anki_rows(kind="ile")), 156)
        self.assertEqual(len(P.anki_rows(kind="time")), 94)
        self.assertEqual(len(P.anki_rows(kind="verbs")), 92)

    def test_tsv_format(self):
        for kind in ("postpositions", "pronouns", "nouns", "ile",
                     "time", "verbs", "all"):
            rows = P.anki_rows(kind=kind)
            for front, back in rows:
                self.assertTrue(front.strip(), kind)
                self.assertTrue(back.strip(), kind)
                self.assertNotIn("\t", front)
                self.assertNotIn("\n", front)

    def test_no_duplicate_cards(self):
        rows = P.anki_rows()
        self.assertEqual(len(rows), len(set(rows)))

    def test_level_filter(self):
        rows = P.anki_rows(level="A1", kind="postpositions")
        self.assertTrue(0 < len(rows) < 61)


class TestCLI(unittest.TestCase):
    def run_cli(self, *args):
        proc = subprocess.run([sys.executable, str(ENGINE), *args],
                              capture_output=True, text=True, timeout=60)
        return proc.returncode, proc.stdout, proc.stderr

    def test_lookup_ok(self):
        code, out, _ = self.run_cli("lookup", "göre")
        self.assertEqual(code, 0)
        self.assertIn("Dative", out)
        self.assertIn("bana göre", out)

    def test_lookup_missing(self):
        code, _, err = self.run_cli("lookup", "yok")
        self.assertEqual(code, 1)
        self.assertIn("نیست", err)

    def test_lookup_json(self):
        code, out, _ = self.run_cli("lookup", "için", "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["postp"], "için")
        self.assertEqual(data["case"], "nom")

    def test_pron(self):
        code, out, _ = self.run_cli("pron", "ben", "sonra")
        self.assertEqual(code, 0)
        self.assertIn("benden sonra", out)
        code, out, _ = self.run_cli("pron", "onlar", "için")
        self.assertEqual(code, 0)
        self.assertIn("onlar için", out)

    def test_pron_noun_only(self):
        code, _, err = self.run_cli("pron", "ben", "boyunca")
        self.assertEqual(code, 1)
        self.assertIn("ضمیر", err)

    def test_ile(self):
        code, out, _ = self.run_cli("ile", "araba")
        self.assertEqual(code, 0)
        self.assertIn("arabayla", out)

    def test_case(self):
        code, out, _ = self.run_cli("case", "kitap", "göre")
        self.assertEqual(code, 0)
        self.assertIn("kitaba göre", out)

    def test_check_exit_codes(self):
        code, _, _ = self.run_cli("check", "Ben senin için geldim.")
        self.assertEqual(code, 0)
        code, out, _ = self.run_cli("check", "Ben için geldim.")
        self.assertEqual(code, 1)
        self.assertIn("TPP-01", out)

    def test_check_json(self):
        code, out, _ = self.run_cli("check", "Ev göre bu doğru.",
                                     "--json")
        self.assertEqual(code, 1)
        data = json.loads(out)
        self.assertEqual(data["findings"][0]["rule"], "TPP-03")

    def test_fix_cli(self):
        code, out, _ = self.run_cli("fix", "Ders sonra geldim.")
        self.assertEqual(code, 1)
        self.assertIn("Dersten sonra geldim.", out)

    def test_list_groups(self):
        code, out, _ = self.run_cli("list", "--group", "abl")
        self.assertEqual(code, 0)
        self.assertIn("8 حرف اضافه", out)
        code, out, _ = self.run_cli("list")
        self.assertEqual(code, 0)
        self.assertIn("30 حرف اضافه", out)

    def test_quiz_cli(self):
        qs = P.quiz_questions(3, seed=11)
        answers = ",".join(q["want"] for q in qs)
        code, out, _ = self.run_cli("quiz", "--n", "3", "--seed", "11",
                                     "--answers", answers)
        self.assertEqual(code, 0)
        self.assertIn("نتیجه: 3 از 3", out)

    def test_anki_cli(self):
        code, out, _ = self.run_cli("anki", "--kind", "verbs")
        self.assertEqual(code, 0)
        self.assertEqual(len(out.strip().splitlines()), 92)

    def test_usage_error(self):
        code, _, _ = self.run_cli("check")
        self.assertEqual(code, 2)
        code, _, _ = self.run_cli("nonsense")
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
