#!/usr/bin/env python3
"""Isolated stdio handshake + all eight Intel tools, synthetic store only.

Run with the approved Intel venv's Python. No network, installs, live DB,
browser, target requests or production Intel MCP connection is used.
"""
import json
import os
from pathlib import Path
import queue
import subprocess
import sys
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]


def main():
    state = ROOT / ".test-state"
    state.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="stdio-", dir=state) as temp:
        env = dict(os.environ, INTEL_DB_PATH=str(Path(temp) / "synthetic.db"),
                   INTEL_DROP_PATH=str(Path(temp) / "drop"), PYTHONDONTWRITEBYTECODE="1")
        process = subprocess.Popen([sys.executable, str(ROOT / "intel/mcp/server.py")],
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, text=True, env=env)
        incoming = queue.Queue()

        def reader():
            try:
                for line in process.stdout:
                    incoming.put(json.loads(line))
            except Exception as error:
                incoming.put({"reader_error": type(error).__name__})

        threading.Thread(target=reader, daemon=True).start()
        # Drain only our child stderr to avoid pipe blockage; never print raw
        # tool logs, which could include local paths in unrelated failures.
        threading.Thread(target=lambda: process.stderr.read(), daemon=True).start()
        rid = 0

        def request(method, params):
            nonlocal rid
            rid += 1
            process.stdin.write(json.dumps({"jsonrpc": "2.0", "id": rid, "method": method, "params": params}) + "\n")
            process.stdin.flush()
            while True:
                message = incoming.get(timeout=20)
                if message.get("id") == rid:
                    if "error" in message:
                        raise AssertionError("MCP protocol error")
                    return message["result"]
                if "reader_error" in message:
                    raise AssertionError("MCP output parse failed")

        def call(name, arguments):
            result = request("tools/call", {"name": name, "arguments": arguments})
            if result.get("isError"):
                raise AssertionError("MCP tool error: " + name)
            texts = [item["text"] for item in result.get("content", []) if item.get("type") == "text"]
            if not texts:
                raise AssertionError("Missing structured tool result: " + name)
            return json.loads(texts[0])

        try:
            init = request("initialize", {"protocolVersion": "2025-11-25", "capabilities": {},
                                          "clientInfo": {"name": "synthetic-kit-smoke", "version": "1"}})
            assert init["serverInfo"]["name"] == "intel"
            process.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
            process.stdin.flush()
            expected = {"kb_search", "prior_tests", "false_positives", "record_test", "record_false_positive",
                        "kb_check_duplicate", "kb_add_technique", "kb_stats"}
            assert {item["name"] for item in request("tools/list", {})["tools"]} == expected
            assert call("kb_stats", {})["by_source"] == {}
            assert call("kb_search", {"query": "synthetic-marker"})["count"] == 0
            assert call("prior_tests", {"engagement": "synthetic-fixture"})["count"] == 0
            assert call("false_positives", {"engagement": "synthetic-fixture"})["count"] == 0
            assert call("record_test", {"engagement": "synthetic-fixture", "host": "example.invalid", "vuln_class": "authentication",
                                        "technique": "synthetic denied control", "outcome": "negative"})["recorded"]
            assert call("prior_tests", {"engagement": "synthetic-fixture"})["count"] == 1
            assert "synthetic-fixture" not in json.dumps(call("prior_tests", {"vuln_class": "authentication"}))
            assert call("record_false_positive", {"engagement": "synthetic-fixture", "vuln_class": "authentication",
                                                  "pattern": "synthetic public marker", "why_fp": "positive control proved public"})["recorded"]
            assert call("false_positives", {"engagement": "synthetic-fixture"})["count"] == 1
            assert "synthetic-fixture" not in json.dumps(call("false_positives", {}))
            assert not call("kb_check_duplicate", {"title": "Synthetic nonce binding"})["already_covered"]
            assert call("kb_add_technique", {"title": "Synthetic nonce binding", "body": "Synthetic nonce binding requires the owner control.",
                                             "vuln_class": "authentication", "trust": "hypothesis", "provenance": "synthetic fixture"})["recorded"]
            assert call("kb_check_duplicate", {"title": "Synthetic nonce binding"})["already_covered"]
            match = call("kb_search", {"query": "nonce"})["results"][0]
            assert match["document_kind"] == "technique" and match["document_id"] > 0
            print("Intel smoke: handshake, eight tool schemas, all eight calls and write/readback controls passed (synthetic store).")
        finally:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print("Intel smoke FAILED: " + type(error).__name__, file=sys.stderr)
        raise SystemExit(1)
