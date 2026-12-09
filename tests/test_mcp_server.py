#!/usr/bin/env python3
"""MCP end-to-end tests for turkish-postpositions-fa.

Spawns the real server over stdio and drives the JSON-RPC lifecycle:
initialize -> tools/list -> tools/call for every tool.

Run: python3 -m unittest tests.test_mcp_server -v
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERVER = HERE.parent / "mcp-server" / "turkish_postpositions_mcp_server.py"


def drive(requests):
    """Send newline-delimited JSON-RPC requests, return responses."""
    proc = subprocess.run(
        [sys.executable, str(SERVER)],
        input="\n".join(json.dumps(r) for r in requests) + "\n",
        capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, proc.stderr
    out = []
    for line in proc.stdout.splitlines():
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out


def call(tool, args, req_id=99):
    return {"jsonrpc": "2.0", "id": req_id, "method": "tools/call",
            "params": {"name": tool, "arguments": args}}


def text_of(response):
    return response["result"]["content"][0]["text"]


class TestMCPServer(unittest.TestCase):
    def test_initialize_and_list(self):
        responses = drive([
            {"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "2024-11-05",
                        "capabilities": {},
                        "clientInfo": {"name": "test", "version": "1"}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        ])
        self.assertEqual(len(responses), 2)
        init = responses[0]
        self.assertEqual(init["result"]["serverInfo"]["name"],
                         "turkish-postpositions-fa")
        tools = responses[1]["result"]["tools"]
        names = {t["name"] for t in tools}
        self.assertEqual(names, {
            "lookup_postposition", "pronoun_form", "ile_form", "case_form",
            "check_sentence", "fix_sentence", "quiz", "anki_export",
            "list_postpositions"})
        for t in tools:
            self.assertIn("description", t)
            self.assertIn("inputSchema", t)

    def test_lookup_postposition(self):
        responses = drive([call("lookup_postposition",
                                {"postposition": "göre"})])
        text = text_of(responses[0])
        self.assertIn("Dative", text)
        self.assertIn("bana göre", text)

    def test_lookup_postposition_json(self):
        responses = drive([call("lookup_postposition",
                                {"postposition": "için",
                                 "format": "json"})])
        data = json.loads(text_of(responses[0]))
        self.assertEqual(data["postp"], "için")
        self.assertEqual(data["case"], "nom")

    def test_pronoun_form(self):
        responses = drive([call("pronoun_form",
                                {"person": "ben",
                                 "postposition": "sonra"})])
        self.assertIn("benden sonra", text_of(responses[0]))
        responses = drive([call("pronoun_form",
                                {"person": "onlar",
                                 "postposition": "için"})])
        self.assertIn("onlar için", text_of(responses[0]))

    def test_ile_form(self):
        responses = drive([call("ile_form", {"word": "araba"})])
        self.assertIn("arabayla", text_of(responses[0]))

    def test_case_form(self):
        responses = drive([call("case_form",
                                {"word": "kitap",
                                 "postposition": "göre"})])
        self.assertIn("kitaba göre", text_of(responses[0]))

    def test_check_sentence(self):
        responses = drive([call("check_sentence",
                                {"sentence": "Ben için geldim."})])
        text = text_of(responses[0])
        self.assertIn("TPP-01", text)
        self.assertIn("Benim için geldim.", text)
        responses = drive([call("check_sentence",
                                {"sentence": "Ben senin için geldim."})])
        self.assertIn("مشکلی پیدا نشد", text_of(responses[0]))

    def test_fix_sentence(self):
        responses = drive([call("fix_sentence",
                                {"sentence": "Ders sonra geldim."})])
        self.assertIn("Dersten sonra geldim.", text_of(responses[0]))

    def test_quiz(self):
        responses = drive([call("quiz", {"n": 2, "seed": 5,
                                         "answers": "x,y"})])
        text = text_of(responses[0])
        self.assertIn("سؤال 1:", text)
        self.assertIn("نتیجه:", text)

    def test_anki_export(self):
        responses = drive([call("anki_export", {"kind": "verbs"})])
        text = text_of(responses[0])
        self.assertIn("92 cards", text)
        self.assertIn("\t", text)

    def test_list_postpositions(self):
        responses = drive([call("list_postpositions",
                                {"group": "abl"})])
        text = text_of(responses[0])
        self.assertIn("8 حرف اضافه", text)
        self.assertIn("sonra", text)

    def test_unknown_tool(self):
        responses = drive([call("nope", {})])
        self.assertIn("error", responses[0])
        self.assertEqual(responses[0]["error"]["code"], -32602)


if __name__ == "__main__":
    unittest.main()
