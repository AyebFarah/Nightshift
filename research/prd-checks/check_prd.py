#!/usr/bin/env python3
"""Consistency checker for docs/product/PRD.md and research/open-questions.md.

Provenance: written by Claude Code in Phase 7 (28 November 2026). It is NOT
the ad hoc script, or the scripts, used for the earlier PRD checks recorded in
docs/COVERAGE.md. Those scripts were not kept. This script re-implements the
same kinds of checks so that a reviewer can rerun them.

This script is NOT part of Nightshift. It is not a prototype and not product
code. It checks document consistency only. Passing it shows that the PRD's IDs
and tables agree with each other. It does not show that any requirement is
correct, implemented or tested.

Checks:
  1. Every FR and NFR defined in sections 4 and 5 has exactly one trace row
     in section 9, with the same priority, and no trace row is orphaned.
  2. Every PT-n cited anywhere in the PRD is defined in section 10.
  3. The PTs an acceptance criterion cites equal the PTs in its trace row's
     Verification column, in both directions.
  4. For each OQ, the FR and NFR IDs in the section 13 "Blocks" column equal
     the requirements whose section 9 "Blocked by" column names that OQ.
  5. No FR, NFR, PT, OQ, SM or OOS ID is referenced without being defined.
  6. The OQ rows of PRD section 13 and research/open-questions.md are
     identical, character for character.
  7. Every Markdown table row in both files has its header's cell count.

Standard library only. Run from any directory:
    python3 research/prd-checks/check_prd.py
Exit status is 0 when every check passes and 1 otherwise.
"""

import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
PRD = os.path.join(ROOT, "docs", "product", "PRD.md")
OQF = os.path.join(ROOT, "research", "open-questions.md")

LINES = open(PRD, encoding="utf-8").read().splitlines()
TEXT = "\n".join(LINES)
OQ_LINES = open(OQF, encoding="utf-8").read().splitlines()

errors = []


def fail(msg):
    errors.append(msg)
    print("FAIL  " + msg)


def section(n):
    """Lines of '## n.' up to the next level-2 heading."""
    start = next((i for i, l in enumerate(LINES) if l.startswith("## %d." % n)), None)
    if start is None:
        sys.exit("Cannot find section %d in %s" % (n, PRD))
    end = next((i for i in range(start + 1, len(LINES)) if LINES[i].startswith("## ")), len(LINES))
    return LINES[start:end]


def split_row(line):
    """Cells of a Markdown table row. An escaped pipe does not split."""
    parts = re.split(r"(?<!\\)\|", line.strip())
    return [c.strip() for c in parts[1:-1]]


def ids(pattern, text):
    return set(re.findall(pattern, text))


def num(i):
    return int(re.search(r"\d+", i).group())


# 1. Requirements and trace rows
defs = {}
for line in section(4) + section(5):
    m = re.match(r"\| ((?:N)?FR-\d+) \|", line)
    if m:
        c = split_row(line)
        if m.group(1) in defs:
            fail("requirement defined twice: " + m.group(1))
        defs[m.group(1)] = {"priority": c[2], "criterion": c[-1]}

trace = {}
for line in section(9):
    m = re.match(r"\| ((?:N)?FR-\d+) \|", line)
    if m:
        if m.group(1) in trace:
            fail("trace row twice: " + m.group(1))
        c = split_row(line)
        trace[m.group(1)] = {"priority": c[1], "verification": c[3], "blocked_by": c[4]}

for r in sorted(set(defs) - set(trace), key=num):
    fail("no trace row for " + r)
for r in sorted(set(trace) - set(defs), key=num):
    fail("trace row for undefined " + r)
for r in sorted(set(defs) & set(trace), key=num):
    if defs[r]["priority"] != trace[r]["priority"]:
        fail("%s priority %s, trace row %s" % (r, defs[r]["priority"], trace[r]["priority"]))

# 2. PT definitions
pts = ids(r"(?m)^\| (PT-\d+)[^|]*\|", "\n".join(section(10)))
for p in sorted(ids(r"\bPT-\d+\b", TEXT) - pts, key=num):
    fail("PT cited but not defined: " + p)

# 3. Acceptance-criterion PTs versus trace-row PTs
for r in sorted(set(defs) & set(trace), key=num):
    a = ids(r"\bPT-\d+\b", defs[r]["criterion"])
    t = ids(r"\bPT-\d+\b", trace[r]["verification"])
    if a != t:
        fail("%s criterion PTs %s, trace row PTs %s" % (r, sorted(a), sorted(t)))

# 4. Section 13 Blocks versus section 9 Blocked by
blocks = {}
oq_rows_prd = []
for line in section(13):
    m = re.match(r"\| (OQ-\d+) \|", line)
    if m:
        oq_rows_prd.append(line)
        blocks[m.group(1)] = ids(r"\b(?:N)?FR-\d+\b", split_row(line)[3])
blocked_by = collections.defaultdict(set)
for r, t in trace.items():
    for oq in ids(r"\bOQ-\d+\b", t["blocked_by"]):
        blocked_by[oq].add(r)
links = 0
for oq in sorted(set(blocks) | set(blocked_by), key=num):
    a, b = blocks.get(oq, set()), blocked_by.get(oq, set())
    links += len(a)
    if a != b:
        fail("%s: in section 13 only %s; in section 9 only %s" % (oq, sorted(a - b, key=num), sorted(b - a, key=num)))

# 5. Undefined references
defined = {
    "FR": {r for r in defs if r.startswith("FR")},
    "NFR": {r for r in defs if r.startswith("NFR")},
    "PT": pts,
    "OQ": set(blocks),
    "SM": ids(r"(?m)^\| (SM-\d+) \|", "\n".join(section(7))),
    "OOS": ids(r"(?m)^\| (OOS-\d+) \|", "\n".join(section(8))),
}
for prefix, known in defined.items():
    for ref in sorted(ids(r"(?<![A-Za-z-])%s-\d+\b" % prefix, TEXT) - known, key=num):
        fail("%s referenced but not defined" % ref)

# 6. OQ table identical in both files
oq_rows_file = [l for l in OQ_LINES if re.match(r"\| OQ-\d+ \|", l)]
if oq_rows_prd != oq_rows_file:
    a, b = set(oq_rows_prd), set(oq_rows_file)
    for l in oq_rows_prd:
        if l not in b:
            fail("OQ row differs (PRD side): " + l[:60])
    for l in oq_rows_file:
        if l not in a:
            fail("OQ row differs (open-questions side): " + l[:60])
    if a == b:
        fail("OQ rows are in a different order")

# 7. Table cell counts
for name, lines in (("PRD.md", LINES), ("open-questions.md", OQ_LINES)):
    header = None
    for i, line in enumerate(lines, 1):
        if line.startswith("|"):
            n = len(split_row(line))
            if header is None:
                header = n
            elif n != header:
                fail("%s line %d has %d cells, header has %d" % (name, i, n, header))
        else:
            header = None

prio = collections.Counter(d["priority"] for d in defs.values())
print("Requirements: %d (%d FR, %d NFR); priorities: %s" % (
    len(defs), sum(r.startswith("FR") for r in defs), sum(r.startswith("NFR") for r in defs),
    ", ".join("%d %s" % (v, k) for k, v in prio.most_common())))
print("Trace rows: %d" % len(trace))
print("PT scenarios defined: %d; requirements citing a PT in their trace row: %d" % (
    len(pts), sum(1 for t in trace.values() if re.search(r"\bPT-\d+\b", t["verification"]))))
print("Open questions: %d in PRD section 13, %d in open-questions.md" % (len(oq_rows_prd), len(oq_rows_file)))
print("Section 13 Blocks to section 9 Blocked by links compared: %d" % links)
print("%d errors" % len(errors))
sys.exit(1 if errors else 0)
