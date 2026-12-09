#!/usr/bin/env python3
"""MCP server for turkish-postpositions-fa — expose the Turkish
postposition engine as tools for any MCP client.

Zero-dependency (Python standard library only). Speaks JSON-RPC 2.0
over stdio, newline-delimited, following the MCP lifecycle:

    initialize -> notifications/initialized -> tools/list -> tools/call

Tools:
    lookup_postposition
        postposition  Turkish postposition, e.g. için, göre, sonra
        format        "text" (default) or "json"
    pronoun_form
        person        ben | sen | o | biz | siz | onlar | kim | bu | şu
        postposition  Turkish postposition (required)
        format        "text" (default) or "json"
    ile_form
        word          Turkish word, e.g. kitap, araba, su (required)
        format        "text" (default) or "json"
    case_form
        word          Turkish word (required)
        postposition  Turkish postposition (required)
        format        "text" (default) or "json"
    check_sentence
        sentence  Turkish sentence to check (required)
        format    "text" (default) or "json"
    fix_sentence
        sentence  Turkish sentence to fix (required)
        format    "text" (default) or "json"
    quiz
        n       number of questions (default 5)
        level   A1 | A2 | B1 (optional)
        seed    integer seed for a reproducible set (optional)
        answers comma-separated answers to score non-interactively
    anki_export
        level   A1 | A2 | B1 (optional)
        kind    postpositions | pronouns | nouns | ile | time | verbs
                | all (default all)
    list_postpositions
        group   nom | dat | abl (optional)
        level   A1 | A2 | B1 (optional)

The server runs skills/turkish-postpositions-fa/scripts/
turkish_postpositions.py as a subprocess; exit-code semantics are
preserved in the returned text (lookup: 1 = not in the curated list;
check: 1 = findings).
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / "skills" / "turkish-postpositions-fa" / "scripts" / "turkish_postpositions.py"

SERVER_INFO = {"name": "turkish-postpositions-fa", "version": "1.0.0"}
PROTOCOL_VERSION = "2024-11-05"


def run_cli(*args):
    proc = subprocess.run([sys.executable, str(ENGINE), *args],
                          capture_output=True, text=True, timeout=120)
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def _with_exit(code, out, err):
    lines = []
    if out:
        lines.append(out)
    if err:
        lines.append("stderr: " + err)
    return "\n".join(lines)


def tool_lookup_postposition(args):
    postp = args.get("postposition")
    if not postp:
        raise ValueError("lookup_postposition requires 'postposition'")
    cmd = ["lookup", postp]
    if args.get("format") == "json":
        cmd.append("--json")
    code, out, err = run_cli(*cmd)
    return _with_exit(code, out, err)


def tool_pronoun_form(args):
    person = args.get("person")
    postp = args.get("postposition")
    if not person or not postp:
        raise ValueError("pronoun_form requires 'person' and 'postposition'")
    cmd = ["pron", person, postp]
    if args.get("format") == "json":
        cmd.append("--json")
    code, out, err = run_cli(*cmd)
    return _with_exit(code, out, err)


def tool_ile_form(args):
    word = args.get("word")
    if not word:
        raise ValueError("ile_form requires 'word'")
    cmd = ["ile", word]
    if args.get("format") == "json":
        cmd.append("--json")
    code, out, err = run_cli(*cmd)
    return _with_exit(code, out, err)


def tool_case_form(args):
    word = args.get("word")
    postp = args.get("postposition")
    if not word or not postp:
        raise ValueError("case_form requires 'word' and 'postposition'")
    cmd = ["case", word, postp]
    if args.get("format") == "json":
        cmd.append("--json")
    code, out, err = run_cli(*cmd)
    return _with_exit(code, out, err)


def tool_check_sentence(args):
    sentence = args.get("sentence")
    if not sentence:
        raise ValueError("check_sentence requires 'sentence'")
    cmd = ["check", sentence]
    if args.get("format") == "json":
        cmd.append("--json")
    code, out, err = run_cli(*cmd)
    return _with_exit(code, out, err)


def tool_fix_sentence(args):
    sentence = args.get("sentence")
    if not sentence:
        raise ValueError("fix_sentence requires 'sentence'")
    cmd = ["fix", sentence]
    if args.get("format") == "json":
        cmd.append("--json")
    code, out, err = run_cli(*cmd)
    return _with_exit(code, out, err)


def tool_quiz(args):
    cmd = ["quiz"]
    if args.get("n"):
        cmd += ["--n", str(args["n"])]
    if args.get("level"):
        cmd += ["--level", args["level"]]
    if args.get("seed") is not None:
        cmd += ["--seed", str(args["seed"])]
    if args.get("answers"):
        cmd += ["--answers", args["answers"]]
    code, out, err = run_cli(*cmd)
    return _with_exit(code, out, err)


def tool_anki_export(args):
    cmd = ["anki"]
    if args.get("level"):
        cmd += ["--level", args["level"]]
    if args.get("kind"):
        cmd += ["--kind", args["kind"]]
    code, out, err = run_cli(*cmd)
    lines = [f"anki exit code: {code}",
             f"{len(out.splitlines())} cards (TSV: front<TAB>back)"]
    if out:
        lines.append(out)
    if err:
        lines.append("stderr: " + err)
    return "\n".join(lines)


def tool_list_postpositions(args):
    cmd = ["list"]
    if args.get("group"):
        cmd += ["--group", args["group"]]
    if args.get("level"):
        cmd += ["--level", args["level"]]
    code, out, err = run_cli(*cmd)
    return _with_exit(code, out, err)


TOOLS = [
    {
        "name": "lookup_postposition",
        "description": (
            "Look up a Turkish postposition: the case its complement "
            "takes (nominative / dative / ablative), its Persian "
            "meaning, an example sentence, and the correct pronoun "
            "forms (benim için, bana göre, benden sonra). From a "
            "hand-checked A1-B1 list of 30 postpositions with Persian "
            "glosses. Use instead of guessing a postposition's case."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "postposition": {"type": "string",
                                "description": "Turkish postposition, e.g. için, göre, sonra"},
                "format": {"type": "string", "enum": ["text", "json"],
                           "description": "output format (default text)"},
            },
            "required": ["postposition"],
        },
    },
    {
        "name": "pronoun_form",
        "description": (
            "Give the correct pronoun form before a Turkish "
            "postposition: için/gibi/kadar take the genitive (benim "
            "için), göre/rağmen/karşı/doğru take the dative (bana "
            "göre), sonra/önce/beri take the ablative (benden sonra). "
            "Onlar is the exception: onlar için, not *onların için."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "person": {"type": "string",
                           "enum": ["ben", "sen", "o", "biz", "siz",
                                    "onlar", "kim", "bu", "şu"],
                           "description": "pronoun person"},
                "postposition": {"type": "string",
                                "description": "Turkish postposition, e.g. için, göre, sonra"},
                "format": {"type": "string", "enum": ["text", "json"],
                           "description": "output format (default text)"},
            },
            "required": ["person", "postposition"],
        },
    },
    {
        "name": "ile_form",
        "description": (
            "Give the attached -le/-la (ile) form of a Turkish word, "
            "with vowel harmony and the y buffer after vowels: evle, "
            "kitapla, arabayla, suyla, İstanbul'la."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "word": {"type": "string",
                         "description": "Turkish word, e.g. kitap, araba, su"},
                "format": {"type": "string", "enum": ["text", "json"],
                           "description": "output format (default text)"},
            },
            "required": ["word"],
        },
    },
    {
        "name": "case_form",
        "description": (
            "Give the correct complement form of a Turkish word before "
            "a postposition: kitap + göre -> kitaba göre, ders + sonra "
            "-> dersten sonra, ev + için -> ev için."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "word": {"type": "string",
                         "description": "Turkish word, e.g. kitap, ders, ev"},
                "postposition": {"type": "string",
                                "description": "Turkish postposition, e.g. göre, sonra, için"},
                "format": {"type": "string", "enum": ["text", "json"],
                           "description": "output format (default text)"},
            },
            "required": ["word", "postposition"],
        },
    },
    {
        "name": "check_sentence",
        "description": (
            "Check a Persian-speaking learner's Turkish sentence for "
            "postposition errors — wrong pronoun case (TPP-01), wrong "
            "noun case before nominative / dative / ablative "
            "postpositions (TPP-02/03/04/07), wrong ile suffix "
            "(TPP-05), kadar-as-until without its dative (TPP-06), "
            "ambiguous kadar case (TPP-08), finite verb before "
            "sonra/önce (TPP-09) — only where deterministically "
            "decidable. Conservative: no finding does not mean the "
            "sentence is perfect. Explanations in Persian, with the "
            "corrected sentence."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "sentence": {"type": "string",
                             "description": "Turkish sentence to check"},
                "format": {"type": "string", "enum": ["text", "json"],
                           "description": "output format (default text)"},
            },
            "required": ["sentence"],
        },
    },
    {
        "name": "fix_sentence",
        "description": (
            "Fix a learner's Turkish sentence: apply the postposition "
            "corrections and re-check until clean. Stops at an "
            "ambiguous fix (kadar's two senses, possessive readings) "
            "and lists the options instead of guessing one."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "sentence": {"type": "string",
                             "description": "Turkish sentence to fix"},
                "format": {"type": "string", "enum": ["text", "json"],
                           "description": "output format (default text)"},
            },
            "required": ["sentence"],
        },
    },
    {
        "name": "quiz",
        "description": (
            "Drill Turkish postpositions: which case a postposition "
            "governs, pronoun forms, ile suffixes, kadar-as-until, "
            "and -DIktAn/-mAdAn clauses before sonra/önce, from the "
            "curated A1-B1 list, with scoring. Pass answers to score "
            "non-interactively; pass a seed for a reproducible set."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "n": {"type": "integer",
                      "description": "number of questions (default 5)"},
                "level": {"type": "string", "enum": ["A1", "A2", "B1"],
                          "description": "restrict to one level"},
                "seed": {"type": "integer",
                         "description": "seed for a reproducible question set"},
                "answers": {"type": "string",
                            "description": "comma-separated answers to score"},
            },
        },
    },
    {
        "name": "anki_export",
        "description": (
            "Export the curated lists as Anki-importable TSV "
            "(front: question; back: answer). Kinds: postpositions "
            "(case + meaning), pronouns (pronoun forms), nouns "
            "(noun + postposition), ile (ile suffixes), time "
            "(time words + kadar/sonra/önce/beri), verbs (-DIktAn / "
            "-mAdAn clauses), all (1,069 cards)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "level": {"type": "string", "enum": ["A1", "A2", "B1"],
                          "description": "restrict to one level"},
                "kind": {"type": "string",
                         "enum": ["postpositions", "pronouns", "nouns",
                                  "ile", "time", "verbs", "all"],
                         "description": "card set (default all)"},
            },
        },
    },
    {
        "name": "list_postpositions",
        "description": (
            "List the curated postpositions (by case group) with "
            "Persian glosses, optionally restricted to one level."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "group": {"type": "string", "enum": ["nom", "dat", "abl"],
                          "description": "postposition case group"},
                "level": {"type": "string", "enum": ["A1", "A2", "B1"],
                          "description": "level filter"},
            },
        },
    },
]

HANDLERS = {
    "lookup_postposition": tool_lookup_postposition,
    "pronoun_form": tool_pronoun_form,
    "ile_form": tool_ile_form,
    "case_form": tool_case_form,
    "check_sentence": tool_check_sentence,
    "fix_sentence": tool_fix_sentence,
    "quiz": tool_quiz,
    "anki_export": tool_anki_export,
    "list_postpositions": tool_list_postpositions,
}


def handle(request):
    method = request.get("method", "")
    req_id = request.get("id")
    params = request.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0", "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {
            "jsonrpc": "2.0", "id": req_id,
            "result": {"tools": TOOLS},
        }
    if method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments") or {}
        handler = HANDLERS.get(name)
        if handler is None:
            return {
                "jsonrpc": "2.0", "id": req_id,
                "error": {"code": -32602,
                          "message": f"unknown tool: {name}"},
            }
        try:
            text = handler(arguments)
            return {
                "jsonrpc": "2.0", "id": req_id,
                "result": {"content": [{"type": "text", "text": text}]},
            }
        except Exception as exc:  # noqa: BLE001 - surface as tool error
            return {
                "jsonrpc": "2.0", "id": req_id,
                "result": {"content": [{"type": "text",
                                        "text": f"error: {exc}"}],
                           "isError": True},
            }
    return {
        "jsonrpc": "2.0", "id": req_id,
        "error": {"code": -32601, "message": f"method not found: {method}"},
    }


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = handle(request)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
