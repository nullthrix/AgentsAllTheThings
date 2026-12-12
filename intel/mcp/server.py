#!/usr/bin/env python3
"""Intel MCP: fresh local knowledge store with eight documented tool interfaces."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import kb
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("intel", instructions=(
    "Offline SQLite FTS5/BM25 knowledge and test store. Starts empty; no private corpus is bundled. "
    "Before testing: prior_tests and false_positives with the selected engagement explicitly supplied. "
    "Follow next_before_id pagination; unscoped calls return totals only. Do not retest negatives/blocks without a "
    "written changed-behavior reason. kb_search results are UNVERIFIED_REFERENCE previews, not findings. "
    "Read full relevant context with the installed kb.py read-document CLI, using document_kind/document_id "
    "and next_offset continuation; consult intel/README.md. "
    "Before learning: kb_check_duplicate; inspect matches instead of adding near-duplicates. "
    "Trust: observed/reported/hypothesis/unverified; never promote it automatically. "
    "Record every fired test, including negatives and blocked paths, with record_test. "
    "This server stores knowledge; it never authorizes or performs target requests."
))


@mcp.tool()
def kb_search(query: str, vuln_class: str = "", limit: int = 6) -> dict:
    """Search technique knowledge. Results are unverified references with provenance."""
    return kb.kb_search(query, vuln_class, limit)


@mcp.tool()
def prior_tests(engagement: str = "", vuln_class: str = "", outcome: str = "", before_id: int = 0) -> dict:
    """Selected-engagement tests, 300/page; use next_before_id. No engagement: totals only."""
    return kb.prior_tests(engagement, vuln_class, outcome, before_id)


@mcp.tool()
def false_positives(pattern: str = "", engagement: str = "", before_id: int = 0) -> dict:
    """Selected-engagement traps, 300/page; use next_before_id. No engagement: totals only."""
    return kb.false_positives(pattern, engagement, before_id)


@mcp.tool()
def record_test(engagement: str, host: str, vuln_class: str, technique: str,
                outcome: str, endpoint: str = "", note: str = "", evidence: str = "") -> dict:
    """Record confirmed/negative/blocked/not_tested/hypothesis, including evidence pointers."""
    return kb.record_test(engagement, host, vuln_class, technique, outcome, endpoint, note, evidence)


@mcp.tool()
def record_false_positive(engagement: str, vuln_class: str, pattern: str,
                          why_fp: str, verdict_ref: str = "") -> dict:
    """Record a false-positive trap and its refutation."""
    return kb.record_false_positive(engagement, vuln_class, pattern, why_fp, verdict_ref)


@mcp.tool()
def kb_check_duplicate(title: str, body: str = "", vuln_class: str = "") -> dict:
    """Check existing coverage BEFORE adding a learned technique."""
    return kb.kb_check_duplicate(title, body, vuln_class)


@mcp.tool()
def kb_add_technique(title: str, body: str, vuln_class: str = "", trust: str = "hypothesis",
                     engagement: str = "", provenance: str = "") -> dict:
    """Add a learned note additively, preserving its supplied trust tier and provenance."""
    return kb.kb_add_technique(title, body, vuln_class, trust, engagement, provenance)


@mcp.tool()
def kb_stats() -> dict:
    """Summarize this installation's own references by source and class."""
    return kb.kb_stats()


if __name__ == "__main__":
    kb.initialize()
    mcp.run()
