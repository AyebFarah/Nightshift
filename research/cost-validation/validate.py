#!/usr/bin/env python3
"""Verification aid for docs/economics/cost-model.md only.

This script is NOT part of Nightshift. It is not a prototype, not a proof of
concept and not product code. It exists only to check the arithmetic of the
cost model document.

What it does:
  1. Reads most input values from section 4 of the cost model (unit prices,
     IN-rows and the section 4.9 audit-store inputs). Some constants are
     hardcoded in this script instead of being read from section 4:
       - the SM-4 weekly ceilings 3, 1 and 0.2 (SM4_APPR, SM4_TRI, SM4_ESC);
       - the KMS rate of 0.03 per 10,000 (KMS_LOW);
       - the 5-minute and 15-minute intervals, as 12 x H and 4 x H (N5, LEASES);
       - the 20 nodes of the reference cluster (REF);
       - the 8.4 Draft 1 call count, and the 3-month and 12-month retentions
         of the Draft 2 audit estimate quoted in section 8;
       - the hosted price pairs in the section 4.2a, 12 and 13 checks;
       - the 11 KB hosted payload in the section 4.9 check;
       - the 51,200 GB and 512,000 GB alternative S3 tier boundaries.
     Some checks (the section 4.2a prices and the KMS 0.03 rate) only compare
     the document text with these constants. They recompute nothing.
  2. Recomputes the figures of sections 4.2a to 19 and the Summary with the formulas of
     section 5, including the operator scaling (F-14), the 90-day telemetry
     retention (IN-33, F-11), the contract-length anchor retention (IN-53)
     and the PR-34 audit-store estimate (F-18).
  3. Reads each displayed figure from the document and prints PASS or FAIL.
     A figure passes when the computed value rounds to the displayed value
     at the number of decimals shown.

Draft 2 values quoted in the document (section 8 comparison table and other
"Draft 2" notes) are recomputed with the Draft 2 rules that the notes in
sections 4, 4.9 and 5 record: 12-month telemetry and anchor retention, a
10 GB audit store, and fixed weekly SM-4 operator counts.

It does not check the prices P-1 to P-14 against cost-research.md. It takes
them as section 4.2 of the cost model states them.

Standard library only. Run from any directory:
    python3 research/cost-validation/validate.py
Exit status is 0 when every check passes and 1 otherwise.
"""

import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DOC = os.path.normpath(os.path.join(HERE, "..", "..", "docs", "economics", "cost-model.md"))

TEXT = open(DOC, encoding="utf-8").read()
LINES = TEXT.splitlines()

# A number not glued to a word, a dot, a caret or a hyphen (so IN-12 or L3 are skipped).
# U+2212 (minus sign) is accepted as a negative sign.
NUM = re.compile(r"(?<![\w.^\-])−?\d[\d,]*(?:\.\d+)?")


class LocateError(Exception):
    pass


def section(prefix):
    """Text of the section whose heading line starts with prefix, up to the next heading of the same or higher level."""
    start = None
    level = None
    for i, line in enumerate(LINES):
        if start is None and line.startswith(prefix):
            start = i
            level = len(line) - len(line.lstrip("#"))
            continue
        if start is not None and line.startswith("#"):
            lv = len(line) - len(line.lstrip("#"))
            if lv <= level:
                return LINES[start:i]
    if start is None:
        raise LocateError("section not found: " + prefix)
    return LINES[start:]


def find_line(substr, sec=None):
    lines = section(sec) if sec else LINES
    hits = [l for l in lines if substr in l]
    if len(hits) != 1:
        raise LocateError("%d lines contain %r" % (len(hits), substr))
    return hits[0]


def cells(line):
    parts = [c.strip() for c in line.split("|")]
    return parts[1:-1]


def nums(text):
    return NUM.findall(text)


def L(substr, cell, n=0, sec=None):
    """Displayed number: the n-th number in table cell `cell` of the unique line containing substr."""
    c = cells(find_line(substr, sec))
    found = nums(c[cell])
    if not found:
        raise LocateError("no number in cell %d of %r" % (cell, substr))
    return found[n]


def T(pattern, sec=None, group=1):
    """Displayed number: a regex group in the unique match within the document or a section."""
    text = "\n".join(section(sec)) if sec else TEXT
    hits = list(re.finditer(pattern, text))
    if len(hits) != 1:
        raise LocateError("%d matches for %r" % (len(hits), pattern))
    return hits[0].group(group)


def clean(s):
    return s.strip().rstrip(".").rstrip(",")


def val(s):
    return float(clean(s).replace(",", "").replace("−", "-"))


def decimals(s):
    s = clean(s)
    return len(s.split(".")[1]) if "." in s else 0


RESULTS = []


def check(name, computed, locate):
    """Compare a computed value with the displayed one. `locate` is a zero-argument callable returning the displayed string."""
    try:
        shown = locate()
    except (LocateError, IndexError) as e:
        RESULTS.append((False, name, computed, "not located: %s" % e))
        return
    tol = 0.5 * 10 ** (-decimals(shown)) + 1e-9 * max(1.0, abs(computed))
    ok = abs(computed - val(shown)) <= tol
    RESULTS.append((ok, name, computed, shown))


# ---------------------------------------------------------------------------
# Inputs, read from section 4 of the document
# ---------------------------------------------------------------------------
S4 = "## 4. Inputs"


def inp(row, cell=2, n=0):
    try:
        return val(L("| %s |" % row, cell, n, S4))
    except (LocateError, IndexError) as e:
        sys.exit("Cannot read input %s from section 4: %s" % (row, e))


H = val(T(r"Hours per month are (\d+)", S4))
P1 = [inp("P-1", 2, i) for i in range(3)]          # m7i xlarge, 2xlarge, 4xlarge
P2 = inp("P-2")                                     # g6.xlarge
P3 = inp("P-3")                                     # g5.xlarge
P4 = [inp("P-4", 2, 0), inp("P-4", 2, 1)]           # EKS standard, extended
P5 = inp("P-5")                                     # gp3 per GB month
P7 = [inp("P-7", 2, i) for i in range(3)]          # S3 tiers
P8 = inp("P-8")                                     # S3 PUT
P9 = inp("P-9")                                     # transfer out
P10 = inp("P-10")                                   # KMS key
P11 = inp("P-11")                                   # KMS asymmetric per 10,000
P12 = inp("P-12")                                   # CloudHSM per hour
SMALL = (inp("P-13", 2, 0), inp("P-13", 2, 1))
MID = (inp("P-14", 2, 0), inp("P-14", 2, 1))
KMS_LOW = 0.03                                      # CR §5 symmetric / RSA 2048 rate quoted in §8 and P-11
check("Inputs: KMS 0.03 rate quoted in §8 lease row", KMS_LOW,
      lambda: T(r"a rate of ([\d.]+) per 10,000 \(symmetric", "## 8."))

VCPU = P1[1] / 8
check("§4.2a derived rate per vCPU hour", VCPU, lambda: T(r"compute costs ([\d.]+) USD per vCPU hour"))
for i, size in enumerate((4, 8, 16)):
    check("§4.2a same vCPU rate for m7i size %d" % size, P1[i] / size, lambda: T(r"compute costs ([\d.]+) USD per vCPU hour"))

BASE = dict(
    s=inp("IN-2"), nodes=inp("IN-3"), node_price=P1[1],
    in5=inp("IN-5"), in6=inp("IN-6"), in7=inp("IN-7"), in8=inp("IN-8"),
    gpu=P2, buy=inp("IN-15"), life=inp("IN-16"), W=inp("IN-17"), pue=inp("IN-18"),
    kwh=inp("IN-19"), maint=inp("IN-20") / 100, pidle=None,
    I=inp("IN-22"), q=inp("IN-23"), k2=inp("IN-24a"), k3=inp("IN-24b"), a=inp("IN-25"),
    Tin=inp("IN-26"), Tout=inp("IN-27"), Pin=MID[0], Pout=MID[1], R=inp("IN-29"),
    tel=inp("IN-30"), tel_days=inp("IN-33"), anchor_kb=inp("IN-35"), L=inp("IN-53"),
    cn=inp("IN-38"), ebs=inp("IN-39"), keys=inp("IN-40"), in41=inp("IN-41"),
    tenant_keys=inp("IN-42"), cpt=inp("IN-43"), tokens=inp("IN-44"),
    appr_min=inp("IN-45", 2, 1), tri=inp("IN-46"), tri_min=inp("IN-46", 2, 1), esc_min=inp("IN-47", 2, 1),
    fte=inp("IN-48"), pay=inp("IN-49"), hours_year=inp("IN-50"), load=inp("IN-51"),
    disk_node=inp("IN-11"),
    ret=inp("IN-54"), telb_days=inp("IN-55"), h=inp("IN-56"), rpn=inp("IN-57", 2, 0), rpc=inp("IN-57", 2, 1),
    polling=inp("IN-59"), doc_kb=inp("IN-60", 2, 1), hdr_inc=inp("IN-61", 2, 0), pay_kb=inp("IN-61", 2, 1),
    bpt=inp("IN-62", 2, 0), alias_kb=inp("IN-62", 2, 1), head=inp("IN-63"),
    opscale=1.0, draft=3,
)
LOW = dict(s=inp("IN-2", 3), nodes=inp("IN-3", 3), in6=inp("IN-6", 3), in8=inp("IN-8", 3),
           buy=inp("IN-15", 3), life=inp("IN-16", 3), W=inp("IN-17", 3), pue=inp("IN-18", 3),
           kwh=inp("IN-19", 3), maint=inp("IN-20", 3) / 100, I=inp("IN-22", 3), q=inp("IN-23", 3),
           k2=inp("IN-24a", 3), k3=inp("IN-24b", 3), a=inp("IN-25", 3), Tin=inp("IN-26", 3),
           Tout=inp("IN-27", 3), tel=inp("IN-30", 3), cn=inp("IN-38", 3), pay=inp("IN-49", 3), load=inp("IN-51", 3))
HIGH = dict(s=inp("IN-2", 4), nodes=inp("IN-3", 4), in6=inp("IN-6", 4), in8=inp("IN-8", 4),
            buy=inp("IN-15", 4), life=inp("IN-16", 4), W=inp("IN-17", 4), pue=inp("IN-18", 4),
            kwh=inp("IN-19", 4), maint=inp("IN-20", 4) / 100, I=inp("IN-22", 4), q=inp("IN-23", 4),
            k2=inp("IN-24a", 4), k3=inp("IN-24b", 4), a=inp("IN-25", 4), Tin=inp("IN-26", 4),
            Tout=inp("IN-27", 4), tel=inp("IN-30", 4), cn=inp("IN-38", 4), L=inp("IN-53", 4), load=inp("IN-51", 4))

N5 = 12 * H                 # one record or object every 5 min, per month (IN-34)
LEASES = 4 * H              # FR-79: one renewal every 15 min
WEEKS = 52 / 12             # §10 weekly to monthly
SM4_APPR, SM4_TRI, SM4_ESC = 3.0, 1.0, 0.2   # SM-4 weekly ceilings quoted in IN-45 to IN-47
SM4_BUDGET = BASE["fte"] * BASE["hours_year"] / 12
# Calibrated rates (CM-D2): base I and q reproduce the SM-4 ceilings.
BASE["in45"] = SM4_APPR * WEEKS / BASE["I"]
BASE["in47"] = SM4_ESC * WEEKS / (BASE["I"] * BASE["q"])

# Draft 2 rules, read from the "Draft 2 used ..." notes in sections 4, 4.9 and 5
D2 = dict(draft=2,
          tel_months=val(T(r"Draft 2 used (\d+) months with no source", S4)),
          sink_months=val(T(r"Draft 2 used (\d+) months and 0\.105 GB", "## 5.")),
          in12=val(T(r"Draft 2 used (\d+) GB with no basis", S4)),
          appr_week=val(T(r"\| IN-45 \|.*?Draft 2 used a fixed ([\d.]+) a week", S4)),
          esc_week=val(T(r"\| IN-47 \|.*?Draft 2 used a fixed ([\d.]+) a week", S4)))


def P(**kw):
    p = dict(BASE)
    p.update(kw)
    return p


def P2_(**kw):
    p = P(**kw)
    p.update(D2)
    return p


# ---------------------------------------------------------------------------
# Formulas of section 5
# ---------------------------------------------------------------------------
def s3(gb, b1=50000, b2=500000):
    """S3 Standard storage cost. b1 and b2 are the tier boundaries in GB (section 8 tier boundary note)."""
    t1 = min(gb, b1)
    t2 = min(max(gb - b1, 0), b2 - b1)
    t3 = max(gb - b2, 0)
    return t1 * P7[0] + t2 * P7[1] + t3 * P7[2]


def n_l3(p):
    return p["I"] * p["q"] * p["a"] * p["k3"]


def c_call(p, pin=None, pout=None):
    pin = p["Pin"] if pin is None else pin
    pout = p["Pout"] if pout is None else pout
    return (p["Tin"] * pin + p["Tout"] * pout) / 1e6


def audit(p, mode):
    """F-18. Returns (estimate GB, chain GB, telemetry GB, header bytes/month, payload bytes/month, records/month)."""
    r = p["rpn"] * p["nodes"] + p["rpc"]
    gw = N5 + 2 * N5 + LEASES + N5 + 2 * N5 + p["polling"]
    records = r * N5 + gw + p["hdr_inc"] * p["I"]
    hdr = records * p["h"]
    pl = 2 * N5 * p["anchor_kb"] * 1000 + (LEASES + 2 * N5) * p["doc_kb"] * 1000 + p["I"] * p["pay_kb"] * 1000
    if mode == "hos":
        pl += n_l3(p) * ((p["Tin"] + p["Tout"]) * p["bpt"] + p["alias_kb"] * 1000)
    chain = p["ret"] * (hdr + pl) / 1e9
    telb = p["tel"] * p["telb_days"] * 24 / H
    return chain + telb, chain, telb, hdr, pl, records


def in12(p, mode):
    if p["draft"] == 2:
        return p["in12"]
    return math.ceil(audit(p, mode)[0] * p["head"])


def util(p, mode):
    n = p["I"] * p["q"] * (p["k2"] + p["k3"]) if mode == "loc" else p["I"] * p["q"] * p["k2"]
    return n * p["Tout"] / p["R"] / (H * 3600)


def omk(p, mode="loc"):
    if p["pidle"] is None:
        el = p["W"] * p["pue"] * H / 1000 * p["kwh"]
    else:
        U = util(p, mode)
        el = (p["pidle"] + U * (p["W"] - p["pidle"])) * p["pue"] * H / 1000 * p["kwh"]
    return p["buy"] / p["life"] + el + p["buy"] * p["maint"] / 12


def sink(p):
    months = p["sink_months"] if p["draft"] == 2 else p["L"]
    return N5 * P8 + N5 * months * p["anchor_kb"] * 1000 / 1e9 * P7[0]


def per_cluster(p, mode, plat):
    eks = plat == "eks"
    return dict(
        node=p["nodes"] * (p["in5"] + p["in6"]) * VCPU * H,
        clus=(p["in7"] + p["in8"]) * VCPU * H,
        gpu=p["gpu"] * H if eks else omk(p, mode),
        host=n_l3(p) * c_call(p) if mode == "hos" else 0.0,
        net=p["tel"] * P9 if eks else 0.0,
        disk=(p["nodes"] * p["disk_node"] + in12(p, mode)) * P5,
        sink=sink(p) if eks else 0.0,
    )


def central_store_gb(p, N):
    if p["draft"] == 2:
        months, la = p["tel_months"], p["sink_months"]
    else:
        months, la = p["tel_days"] * 24 / H, p["L"]
    return N * (months * p["tel"] + N5 * la * p["anchor_kb"] * 1000 / 1e9)


def central(p, N):
    fixed = P4[0] * H + p["cn"] * P1[1] * H + p["ebs"] * P5 + p["keys"] * P10
    pc = p["in41"] * VCPU * H + p["tenant_keys"] / p["cpt"] * P10 + p["tokens"] * P11 / 10000
    store = s3(central_store_gb(p, N)) + N * 2 * N5 * P8
    return fixed, pc, store


def fleet(p, mode, N):
    e, o = per_cluster(p, mode, "eks"), per_cluster(p, mode, "omk")
    lines = {k: N * (p["s"] * e[k] + (1 - p["s"]) * o[k]) for k in e}
    fixed, pc, store = central(p, N)
    lines["central"] = fixed + N * pc
    lines["cstore"] = store
    return sum(lines.values()), lines


def rate(p):
    return p["pay"] / p["hours_year"] * p["load"]


def op_parts(p):
    k = p["opscale"]
    if p["draft"] == 2:
        A, E = p["appr_week"] * WEEKS * k, p["esc_week"] * WEEKS * k
    else:
        A, E = p["in45"] * p["I"] * k, p["in47"] * p["I"] * p["q"] * k
    T_ = p["tri"] * WEEKS * k
    minutes = A * p["appr_min"] + T_ * p["tri_min"] + E * p["esc_min"]
    return minutes, A, T_, E


def op(p):
    return op_parts(p)[0] / 60 * rate(p)


def cell(p, mode, N, with_op=False):
    return fleet(p, mode, N)[0] / N + (op(p) if with_op else 0.0)


REF = 20 * P1[1] * H + P4[0] * H


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------
B = P()
B2 = P2_()
MODES = (("loc", "Local GPU"), ("hos", "Hosted"))

# §4 derived input notes
S = S4
check("IN-11 GiB understatement at 20 nodes", 20 * (2 * 2 ** 30 / 1e9 - 2) * P5,
      lambda: T(r"so this understates disk by .*? = ([\d.]+) USD", S))
check("IN-33 90 days in months", B["tel_days"] * 24 / H, lambda: L("| IN-33 |", 2, 4, S))
check("IN-34 objects per month", N5, lambda: L("| IN-34 |", 2, 0, S))
check("IN-45 approvals a month at base", B["in45"] * B["I"], lambda: T(r"base I = 20 gives ([\d.]+) approvals a month", S))
check("IN-45 rate", B["in45"], lambda: L("| IN-45 |", 2, 0, S))
check("IN-45 low", B["in45"] / 2, lambda: L("| IN-45 |", 3, 0, S))
check("IN-45 high", B["in45"] * 2, lambda: L("| IN-45 |", 4, 0, S))
check("IN-47 escalations a month at base", B["in47"] * B["I"] * B["q"], lambda: T(r"q = 0\.3 give ([\d.]+) escalations a month", S))
check("IN-47 rate", B["in47"], lambda: L("| IN-47 |", 2, 0, S))
check("IN-47 low", B["in47"] / 2, lambda: L("| IN-47 |", 3, 0, S))
check("IN-47 high", B["in47"] * 2, lambda: L("| IN-47 |", 4, 0, S))
r0144 = dict(B)
r0144["in47"] = 0.144
check("IN-47 rounded-rate base", op(r0144), lambda: T(r"The rounded 0\.144 would give ([\d.]+) USD", S))
check("IN-47 exact-rate base", op(B), lambda: T(r"which keeps the base at ([\d.]+) USD", S))
check("IN-55 30 days in months", B["telb_days"] * 24 / H, lambda: L("| IN-55 |", 2, 4, S))
check("IN-57 streams at 20 nodes", B["rpn"] * B["nodes"] + B["rpc"], lambda: L("| IN-57 |", 2, 2, S))
check("IN-58 gateway and inbound records", N5 + 2 * N5 + LEASES + N5 + 2 * N5, lambda: L("| IN-58 |", 2, 0, S))
check("IN-62 hosted payload per call, KB", ((B["Tin"] + B["Tout"]) * B["bpt"] + B["alias_kb"] * 1000) / 1000,
      lambda: T(r"per hosted L3 call: (\d+) KB at base", S))
check("IN-12 base estimate in row", audit(B, "loc")[0], lambda: T(r"The base estimate is ([\d.]+) GB in both modes", S))

# §4.2a c per call
for model, eff, pin, pout in (("Claude Sonnet 5.5", "Read", 2.00, 10.00), ("Claude Haiku 5.5, prompts", "Read", 0.10, 0.50),
                              ("GPT 6.2 Sol", "Read", 2.00, 10.00), ("GPT 6 Luna", "Read", 0.10, 0.50),
                              ("Gemini 4 Carbon | 2.00", "Until", 2.00, 10.00), ("Gemini 4 Carbon | 4.00", "From", 4.00, 20.00),
                              ("Gemini 3.8 Flash | 0.75", "Until", 0.75, 3.75), ("Gemini 3.8 Flash | 1.50", "From", 1.50, 7.50)):
    line = find_line("| " + model, S)
    c = cells(line)
    check("§4.2a input price %s" % model, pin, lambda c=c: nums(c[2])[0])
    check("§4.2a output price %s" % model, pout, lambda c=c: nums(c[3])[0])
    check("§4.2a c per call %s" % model, c_call(B, pin, pout), lambda c=c: nums(c[6])[0])

# §4.9 audit estimate
est_l, chain_l, telb_l, hdr_l, pl_l, rec_l = audit(B, "loc")
est_h, chain_h = audit(B, "hos")[0], audit(B, "hos")[1]
check("§4.9 header records a month", rec_l, lambda: L("| Headers per month:", 1, 0, S))
check("§4.9 header MB a month", hdr_l / 1e6, lambda: L("| Headers per month:", 1, 1, S))
check("§4.9 payload MB a month", pl_l / 1e6, lambda: L("| Payload per month:", 1, 0, S))
check("§4.9 anchor payloads a month", 2 * N5, lambda: L("| Payload per month:", 0, 0, S))
check("§4.9 lease, revocation-list and hold-state payloads a month", LEASES + 2 * N5, lambda: L("| Payload per month:", 0, 2, S))
check("§4.9 hosted payload MB a month", n_l3(B) * 11000 / 1e6, lambda: L("| Payload per month:", 2, -1, S))
check("§4.9 N_L3 in payload row", n_l3(B), lambda: L("| Payload per month:", 2, 1, S))
check("§4.9 chain GB, local", chain_l, lambda: L("| Chain over 13 months", 1, 0, S))
check("§4.9 chain GB, hosted", chain_l, lambda: L("| Chain over 13 months", 2, 0, S))
check("§4.9 hosted chain increment GB", chain_h - chain_l, lambda: L("| Chain over 13 months", 2, -1, S))
check("§4.9 full telemetry bytes GB", telb_l, lambda: L("| Full telemetry bytes", 1, -1, S))
check("§4.9 full telemetry months", B["telb_days"] * 24 / H, lambda: T(r"Full telemetry bytes, 1 GB × ([\d.]+) months", S))
check("§4.9 estimate, local", est_l, lambda: L("| **Estimate**", 1, 0, S))
check("§4.9 estimate, hosted", est_h, lambda: L("| **Estimate**", 2, 0, S))
check("§4.9 IN-12, local", in12(B, "loc"), lambda: L("| IN-12: estimate", 1, 0, S))
check("§4.9 IN-12, hosted", in12(B, "hos"), lambda: L("| IN-12: estimate", 2, 0, S))
check("§4.9 mode split", est_h - est_l, lambda: T(r"hosted mode adds ([\d.]+) GB per cluster\. This falls", S))
check("§4.9 IN-12 at 5 nodes", in12(P(nodes=LOW["nodes"]), "loc"), lambda: T(r"IN-12 is (\d+) GB at 5 nodes", S))
check("§4.9 IN-12 at 200 nodes", in12(P(nodes=HIGH["nodes"]), "loc"), lambda: T(r"and (\d+) GB at 200 nodes, because", S))
check("§4.9 IN-12 at 0.2 GB telemetry", in12(P(tel=LOW["tel"]), "loc"), lambda: T(r"It is (\d+) GB at 0\.2 GB of telemetry", S))
check("§4.9 IN-12 at 5 GB telemetry", in12(P(tel=HIGH["tel"]), "loc"), lambda: T(r"of telemetry and (\d+) GB at 5 GB\.", S))
for lab, kw in (("I = 5", dict(I=LOW["I"])), ("I = 100", dict(I=HIGH["I"])),
                ("token low", dict(Tin=LOW["Tin"], Tout=LOW["Tout"])), ("token high", dict(Tin=HIGH["Tin"], Tout=HIGH["Tout"]))):
    for m in ("loc", "hos"):
        check("§4.9 IN-12 stays 10 GB, %s, %s" % (lab, m), in12(P(**kw), m), lambda: T(r"Incident and token cases leave it at (\d+) GB", S))

# §5 formulas and rounding example
S = "## 5."
check("F-8 anchor GB at L = 13", N5 * B["L"] / 1e6, lambda: T(r"At base L = 13: [\d.]+ \+ ([\d.]+) GB", S))
check("F-8 anchor PUT cost", N5 * P8, lambda: T(r"At base L = 13: ([\d.]+) \+", S))
check("F-11 telemetry months", B["tel_days"] * 24 / H, lambda: T(r"At base: N × \(([\d.]+) \+", S))
check("F-11 anchor GB", N5 * B["L"] / 1e6, lambda: T(r"At base: N × \([\d.]+ \+ ([\d.]+)\) GB", S))
check("F-11 Draft 2 anchor GB", N5 * 12 / 1e6, lambda: T(r"12 × telemetry GB \+ ([\d.]+) GB\)", S))
check("F-14 triage minutes", B["tri"] * WEEKS * B["tri_min"], lambda: T(r"0\.65 × I × 2 \+ ([\d.]+) × 1", S))
check("F-14 escalation rate", B["in47"], lambda: T(r"\+ ([\d.]+) × I × q × 12", S))
check("F-19 leases a month", LEASES, lambda: T(r"= ([\d,]+) per cluster a month \(FR-79\)", S))
gpu_omk = omk(B)
check("§5 rounding, rounded", 50 * round(P2 * H, 2) + 50 * round(gpu_omk, 2), lambda: T(r"50 × 94\.80 = ([\d,.]+), while", S))
check("§5 rounding, unrounded", 50 * P2 * H + 50 * gpu_omk, lambda: T(r"94\.80206 = ([\d,.]+) \(", S))

# §6 reference cluster
S = "## 6."
check("§6 control plane", P4[0] * H, lambda: L("| EKS control plane, standard support", 1, -1, S))
for i, col in enumerate((1, 2, 3)):
    nt = (P1[1], P1[0], P1[2])[i]
    check("§6 worker nodes col %d" % col, 20 * nt * H, lambda col=col: L("| Worker nodes, 20", col, -1, S))
    check("§6 reference col %d" % col, 20 * nt * H + P4[0] * H, lambda col=col: L("| **Reference EKS cluster**", col, 0, S))
check("§6 extended support add", (P4[1] - P4[0]) * H, lambda: L("| Extended Kubernetes", 2, 0, S))
check("§6 extended support at base", REF + (P4[1] - P4[0]) * H, lambda: L("| Extended Kubernetes", 2, 1, S))
check("§6 large cluster reference", P4[0] * H + 200 * P1[1] * H, lambda: L("| PRD large cluster", 2, -1, S))

# §7 per cluster by platform
S = "## 7."
for col, (m, plat) in enumerate((("loc", "eks"), ("hos", "eks"), ("loc", "omk"), ("hos", "omk")), start=1):
    pc = per_cluster(B, m, plat)
    check("§7 node %s %s" % (m, plat), pc["node"], lambda col=col: L("| Node |", col, 0, S))
    check("§7 cluster %s %s" % (m, plat), pc["clus"], lambda col=col: L("| Cluster |", col, 0, S))
    check("§7 GPU %s %s" % (m, plat), pc["gpu"], lambda col=col: L("| GPU, local inference", col, 0, S))
    check("§7 hosted L3 %s %s" % (m, plat), pc["host"], lambda col=col: L("| Hosted L3 API calls", col, 0, S))
    if plat == "eks":
        check("§7 network %s" % m, pc["net"], lambda col=col: L("| Network |", col, 0, S))
        check("§7 sink %s" % m, pc["sink"], lambda col=col: L("| Customer anchor sink", col, 0, S))
    check("§7 disk %s %s" % (m, plat), pc["disk"], lambda col=col: L("| In-cluster disk", col, 0, S))
    check("§7 subtotal %s %s" % (m, plat), sum(pc.values()), lambda col=col: L("| **Subtotal before central", col, 0, S))
check("§7 g5 high case", P3 * H, lambda: T(r"1\.006 × 730 = ([\d.]+)", S))
check("§7 OMK capital", B["buy"] / B["life"], lambda: T(r"Capital: 3,000 ÷ 48 = ([\d.]+)", S))
check("§7 OMK kWh", B["W"] * B["pue"] * H / 1000, lambda: T(r"= ([\d.]+) kWh", S))
check("§7 OMK electricity", B["W"] * B["pue"] * H / 1000 * B["kwh"], lambda: T(r"kWh, × 0\.0914 = ([\d.]+)", S))
check("§7 OMK maintenance", B["buy"] * B["maint"] / 12, lambda: T(r"Maintenance: 3,000 × 0\.10 ÷ 12 = ([\d.]+)", S))
check("§7 OMK total", gpu_omk, lambda: T(r"Total: ([\d.]+)\.", S))
pl_, ph_ = P(**{k: LOW[k] for k in ("buy", "life", "W", "pue", "kwh", "maint")}), P(**{k: HIGH[k] for k in ("buy", "life", "W", "pue", "kwh", "maint")})
for tag, pp in (("Low", pl_), ("High", ph_)):
    parts = (pp["buy"] / pp["life"], pp["W"] * pp["pue"] * H / 1000 * pp["kwh"], pp["buy"] * pp["maint"] / 12)
    pat = r"%s case[^:]*: ([\d.]+) \+ ([\d.]+) \+ ([\d.]+) = ([\d.]+)" % tag
    for g, v in enumerate(parts + (sum(parts),), start=1):
        check("§7 OMK %s case part %d" % (tag.lower(), g), v, lambda pat=pat, g=g: T(pat, S, g))
check("§7 N_L3", n_l3(B), lambda: T(r"20 × 0\.3 × 0\.7 × 1 = ([\d.]+) per month\.", S))
check("§7 mid tier input part", n_l3(B) * B["Tin"] / 1e6 * MID[0], lambda: T(r"× 10\.00 = ([\d.]+) \+", S))
check("§7 mid tier output part", n_l3(B) * B["Tout"] / 1e6 * MID[1], lambda: T(r"× 10\.00 = [\d.]+ \+ ([\d.]+) =", S))
check("§7 mid tier total", n_l3(B) * c_call(B), lambda: T(r"× 10\.00 = [\d.]+ \+ [\d.]+ = ([\d.]+)", S))
check("§7 small tier input part", n_l3(B) * B["Tin"] / 1e6 * SMALL[0], lambda: T(r"× 0\.50 = ([\d.]+) \+", S))
check("§7 small tier output part", n_l3(B) * B["Tout"] / 1e6 * SMALL[1], lambda: T(r"× 0\.50 = [\d.]+ \+ ([\d.]+) =", S))
check("§7 small tier total", n_l3(B) * c_call(B, *SMALL), lambda: T(r"× 0\.50 = [\d.]+ \+ [\d.]+ = ([\d.]+)", S))
d1 = 8.4
check("§7 Draft 1 corrected small tier, 8.4 calls", d1 * c_call(B, *SMALL), lambda: T(r"was 0\.00168 \+ 0\.0021 = ([\d.]+)", S))
check("§7 Draft 1 corrected input part", d1 * B["Tin"] / 1e6 * SMALL[0], lambda: T(r"was ([\d.]+) \+ 0\.0021", S))
check("§7 N_loc", B["I"] * B["q"] * (B["k2"] + B["k3"]), lambda: T(r"\(1 \+ 1\) = (\d+) per month", S))
check("§7 N_L2", B["I"] * B["q"] * B["k2"], lambda: T(r"N_L2 = 20 × 0\.3 × 1 = (\d+) per month", S))
check("§7 N_L2 allowlisted", B["I"] * B["q"] * B["a"] * B["k2"], lambda: T(r"or 20 × 0\.3 × 0\.7 × 1 = ([\d.]+) if", S))
check("§7 disk working", per_cluster(B, "loc", "eks")["disk"], lambda: T(r"Disk: \(20 × 2 \+ 10\) × 0\.08 = ([\d.]+)", S))
check("§7 sink PUTs", N5 * P8, lambda: T(r"8,760 × 0\.000005 = ([\d.]+), plus", S))
check("§7 sink GB", N5 * B["L"] / 1e6, lambda: T(r"plus ([\d.]+) GB × 0\.023 = [\d.]+\. Total", S))
check("§7 sink storage", N5 * B["L"] / 1e6 * P7[0], lambda: T(r"GB × 0\.023 = ([\d.]+)\. Total", S))
check("§7 sink total", sink(B), lambda: T(r"Total ([\d.]+)\. Draft 2 kept", S))
check("§7 Draft 2 sink GB", N5 * 12 / 1e6, lambda: T(r"12 months: ([\d.]+) GB, ", S))
check("§7 Draft 2 sink storage", N5 * 12 / 1e6 * P7[0], lambda: T(r"12 months: [\d.]+ GB, ([\d.]+), total", S))
check("§7 Draft 2 sink total", sink(B2), lambda: T(r"12 months: [\d.]+ GB, [\d.]+, total ([\d.]+)", S))
check("§7 subtotal unrounded, Draft 2", sum(per_cluster(B2, "loc", "eks").values()), lambda: T(r"moves from ([\d.]+) to", S))
check("§7 subtotal unrounded, Draft 3", sum(per_cluster(B, "loc", "eks").values()), lambda: T(r"moves from [\d.]+ to ([\d.]+)\.", S))

# §8 central
S = "## 8."
fixed, pcp, _ = central(B, 100)
check("§8 control plane", P4[0] * H, lambda: L("| Fixed block: EKS control plane", 2, 0, S))
check("§8 worker nodes", B["cn"] * P1[1] * H, lambda: L("| Fixed block: worker nodes", 2, 0, S))
check("§8 EBS", B["ebs"] * P5, lambda: L("| Fixed block: EBS", 2, 0, S))
check("§8 fixed keys", B["keys"] * P10, lambda: L("| Fixed block: fixed keys", 2, 0, S))
check("§8 fixed block total", fixed, lambda: L("| **Fixed block total**", 2, 0, S))
check("§8 per-cluster compute", B["in41"] * VCPU * H, lambda: L("| Per cluster: compute", 2, 0, S))
check("§8 tenant keys", B["tenant_keys"] / B["cpt"] * P10, lambda: L("| Per cluster: tenant keys", 2, 0, S))
check("§8 token signing", B["tokens"] * P11 / 10000, lambda: L("| Per cluster: token signing", 2, 0, S))
check("§8 per-cluster part", pcp, lambda: L("| **Per-cluster part**", 2, 0, S))
for N in (100, 10000):
    tag = "N = %s" % format(N, ",")
    fx, pc_, st = central(B, N)
    fx2, pc2, st2 = central(B2, N)
    check("§8 central GB %s" % tag, central_store_gb(B, N), lambda tag=tag: L("| Central storage at %s" % tag, 1, 0, S))
    check("§8 central PUTs %s" % tag, N * 2 * N5, lambda tag=tag: L("| Central storage at %s" % tag, 1, 2, S))
    check("§8 central storage %s" % tag, st, lambda tag=tag: L("| Central storage at %s" % tag, 2, 0, S))
    check("§8 central per cluster %s" % tag, fx / N + pc_ + st / N, lambda tag=tag: L("| **Central per cluster, %s**" % tag, 2, 0, S))
    check("§8 storage share per cluster %s" % tag, st / N, lambda tag=tag: T(r"\*\*Central per cluster, %s\*\* \|[^|]*central storage, ([\d.]+)\)" % re.escape(tag), S))
    row = "| %s |" % format(N, ",")
    check("§8 table Draft 2 GB %s" % tag, central_store_gb(B2, N), lambda row=row: L(row, 1, 0, S))
    check("§8 table Draft 2 USD %s" % tag, st2, lambda row=row: L(row, 1, 1, S))
    check("§8 table Draft 3 GB %s" % tag, central_store_gb(B, N), lambda row=row: L(row, 2, 0, S))
    check("§8 table Draft 3 USD %s" % tag, st, lambda row=row: L(row, 2, 1, S))
    check("§8 table change USD %s" % tag, st - st2, lambda row=row: L(row, 3, 0, S))
    check("§8 table change per cluster %s" % tag, (st - st2) / N, lambda row=row: L(row, 3, 1, S))
check("§8 PUT line N = 100", 100 * 2 * N5 * P8, lambda: T(r"The PUT line \(([\d.,]+) and", S))
check("§8 PUT line N = 10,000", 10000 * 2 * N5 * P8, lambda: T(r"The PUT line \([\d.,]+ and ([\d.,]+) USD\)", S))
aud = P(draft=2, tel_months=3, sink_months=12, in12=10, appr_week=3, esc_week=0.2)
check("§8 audit estimate N = 100 (3 months, 12 months)", central(aud, 100)[2], lambda: T(r"audit estimated ([\d.,]+) and", S))
check("§8 audit estimate N = 10,000", central(aud, 10000)[2], lambda: T(r"audit estimated [\d.,]+ and ([\d.,]+) USD", S))
check("§8 Draft 3 telemetry months", B["tel_days"] * 24 / H, lambda: T(r"Draft 3 uses ([\d.]+) months and", S))
hi_tel = P(tel=HIGH["tel"])
check("§8 5 GB telemetry GB at 10,000", central_store_gb(hi_tel, 10000), lambda: T(r"N = 10,000 \(([\d,]+) GB\)", S))
gb = central_store_gb(hi_tel, 10000)
# Tiers read as "first 50 TB" and "next 450 TB" with 1 TB = 1,024 GB: boundaries at 51,200 and 512,000 GB.
BOUNDARY_EFFECT = s3(gb, 51200, 512000) - s3(gb)
check("§8 51,200 GB boundary effect", BOUNDARY_EFFECT, lambda: T(r"boundary would add ([\d.]+) USD a month", S))
check("§8 revocation re-signs a month", N5, lambda: T(r"every 5 min `\[GUESS\]` \(AD-4, AD-17\), ([\d,]+) times", S))
check("§8 lease signatures a month", LEASES, lambda: T(r"which is ([\d,]+) signatures per cluster a month \(F-19\)", S))
check("§8 lease cost, low rate", LEASES * KMS_LOW / 10000, lambda: T(r"RSA 2048\) gives ([\d.]+) USD", S))
check("§8 lease cost, high rate", LEASES * P11 / 10000, lambda: T(r"\(other asymmetric\) gives ([\d.]+)\.", S))
check("§8 lease fleet low N = 100", 100 * LEASES * KMS_LOW / 10000, lambda: T(r"that is ([\d.]+) to [\d.]+ USD a month at N = 100", S))
check("§8 lease fleet high N = 100", 100 * LEASES * P11 / 10000, lambda: T(r"that is [\d.]+ to ([\d.]+) USD a month at N = 100", S))
check("§8 lease fleet low N = 10,000", 10000 * LEASES * KMS_LOW / 10000, lambda: T(r"and ([\d.]+) to [\d.]+ at N = 10,000 `", S))
check("§8 lease fleet high N = 10,000", 10000 * LEASES * P11 / 10000, lambda: T(r"and [\d.]+ to ([\d.]+) at N = 10,000 `", S))

# §9.1 cells and line breakdown
S = "## 9."
LINE_ROWS = (("| Node |", "node"), ("| Cluster |", "clus"), ("| GPU, local inference infrastructure |", "gpu"),
             ("| Hosted L3 API calls |", "host"), ("| Network, EKS proxy |", "net"), ("| In-cluster disk |", "disk"),
             ("| Customer anchor sink, EKS |", "sink"), ("| Central, fixed plus per cluster |", "central"),
             ("| Central storage |", "cstore"))
col = 0
for m, mlabel in MODES:
    for N in (100, 10000):
        col += 1
        tot, lines = fleet(B, m, N)
        rowkey = "| %s | %s |" % (mlabel if m == "loc" else "Hosted (local L2, hosted L3)", format(N, ","))
        check("§9.1 total %s N=%d" % (m, N), tot, lambda r=rowkey: T(re.escape(r) + r" ([\d,.]+) \|", "### 9.1"))
        check("§9.1 per cluster %s N=%d" % (m, N), tot / N, lambda r=rowkey: T(re.escape(r) + r" [\d,.]+ \| ([\d,.]+) \|", "### 9.1"))
        check("§9.1 share %s N=%d" % (m, N), tot / N / REF * 100, lambda r=rowkey: T(re.escape(r) + r" [\d,.]+ \| [\d,.]+ \| ([\d.]+)%", "### 9.1"))
        for key, k in LINE_ROWS:
            check("§9.1 line %s %s N=%d" % (k, m, N), lines[k], lambda key=key, col=col: L(key, col, 0, "### 9.1"))
        check("§9.1 breakdown total %s N=%d" % (m, N), tot, lambda col=col: L("| **Total, incomplete**", col, 0, "### 9.1"))
        tot2 = tot + N * op(B)
        check("§9.2 total %s N=%d" % (m, N), tot2, lambda r=rowkey: T(re.escape(r) + r" ([\d,.]+) \|", "### 9.2"))
        check("§9.2 per cluster %s N=%d" % (m, N), tot2 / N, lambda r=rowkey: T(re.escape(r) + r" [\d,.]+ \| ([\d,.]+) \|", "### 9.2"))
        check("§9.2 share %s N=%d" % (m, N), tot2 / N / REF * 100, lambda r=rowkey: T(re.escape(r) + r" [\d,.]+ \| [\d,.]+ \| ([\d.]+)%", "### 9.2"))
        orvex = lines["central"] + lines["cstore"]
        open_ = tot - orvex - lines["sink"]
        check("§9.4 Orvex %s N=%d" % (m, N), orvex, lambda col=col: L("| Orvex platform infrastructure", col + 1, 0, "### 9.4"))
        check("§9.4 customer %s N=%d" % (m, N), lines["sink"], lambda col=col: L("| Customer-side incremental", col + 1, 0, "### 9.4"))
        check("§9.4 open %s N=%d" % (m, N), open_, lambda col=col: L("| Open, payer not determined", col + 1, 0, "### 9.4"))
        check("§9.4 total %s N=%d" % (m, N), tot, lambda col=col: L("| **Infrastructure total, incomplete**", col + 1, 0, "### 9.4"))
        check("§9.4 operator labour %s N=%d" % (m, N), N * op(B), lambda col=col: L("| Orvex operational labour | Operator time", col + 1, 0, "### 9.4"))
        for sc, s in ((2, 0.0), (3, 0.5), (4, 1.0)):
            row = "| %s | %s |" % ("Local GPU" if m == "loc" else "Hosted", format(N, ","))
            check("§9.3 %s N=%d s=%.1f" % (m, N, s), cell(P(s=s), m, N), lambda row=row, sc=sc: L(row, sc, 0, "### 9.3"))
check("§9.1 rounding check unrounded", 50 * P2 * H + 50 * gpu_omk, lambda: T(r"94\.80206 = ([\d,.]+)\. With", "### 9.1"))
check("§9.1 rounding check rounded", 50 * round(P2 * H, 2) + 50 * round(gpu_omk, 2), lambda: T(r"94\.80 gives ([\d,.]+)\.", "### 9.1"))
check("§9.1 Draft 1 storage line N = 100", sum(fleet(B2, "loc", 100)[1][k] for k in ("disk", "sink")), lambda: T(r"one storage line, ([\d,.]+) and", "### 9.1"))
check("§9.1 Draft 1 storage line N = 10,000", sum(fleet(B2, "loc", 10000)[1][k] for k in ("disk", "sink")), lambda: T(r"one storage line, [\d,.]+ and ([\d,.]+)\.", "### 9.1"))
check("§9.1 reference in header", REF, lambda: T(r"Share of reference EKS cluster \(([\d,.]+)\)", "### 9.1"))
check("§9.2 operator base", op(B), lambda: T(r"Operator cost is ([\d.]+) USD per cluster", "### 9.2"))
eks_all = cell(P(s=1.0), "loc", 10000)
check("§9.3 all-EKS local 10,000", eks_all, lambda: T(r"is ([\d.]+) ÷ 5,959\.72", "### 9.3"))
check("§9.3 all-EKS share", eks_all / REF * 100, lambda: T(r"5,959\.72 = ([\d.]+)% of the reference", "### 9.3"))
check("§9.3 low reference", 20 * P1[0] * H + P4[0] * H, lambda: T(r"low reference of ([\d,.]+)", "### 9.3"))
check("§9.3 high reference", 20 * P1[2] * H + P4[0] * H, lambda: T(r"high reference of ([\d,.]+)", "### 9.3"))

# §10 operator overhead
S = "## 10."
r_ = rate(B)
check("§10 base operator cost", op(B), lambda: L("| Orvex operator time, per cluster", 2, 0, S))
check("§10 operator cost I = 5", op(P(I=LOW["I"])), lambda: L("| Orvex operator time, per cluster", 2, 1, S))
check("§10 operator cost I = 100", op(P(I=HIGH["I"])), lambda: L("| Orvex operator time, per cluster", 2, 3, S))
check("§10 hours at base", op_parts(B)[0] / 60, lambda: T(r"= ([\d.]+) h \|", S))
check("§10 rate in formula", r_, lambda: T(r"÷ 60 × ([\d.]+) USD per hour", S))
check("§10 escalations at base in formula", op_parts(B)[3], lambda: T(r"\+ ([\d.]+) × 12\) ÷ 60 = ", S))
check("§10 approvals at base in formula", op_parts(B)[1], lambda: T(r"q = 0\.3: \(([\d.]+) × 2 \+", S))
check("§10 SM-4 gap per cluster week", (SM4_BUDGET * 60 / 10000 - op_parts(B)[0]) / WEEKS,
      lambda: T(r"The gap is SM-4's ([\d.]+) min per cluster week unallocated", S))
check("§10 loaded rate", r_, lambda: L("| Loaded hourly rate", 2, 0, S))
check("§10 rate low", LOW["pay"] / B["hours_year"] * LOW["load"], lambda: T(r"1\.2 = ([\d.]+)\. High", S))
check("§10 rate high", B["pay"] / B["hours_year"] * HIGH["load"], lambda: T(r"1\.4 = ([\d.]+) \|", S))
fleet_h = {I: op_parts(P(I=I))[0] / 60 * 10000 for I in (LOW["I"], B["I"], HIGH["I"])}
check("§10 fleet check hours", fleet_h[B["I"]], lambda: T(r"At base, ([\d,]+) operator hours", S))
check("§10 SM-4 budget hours", SM4_BUDGET, lambda: T(r"÷ 12 = ([\d,]+) hours\. The gap", S))
check("§10 40 FTE cost", B["fte"] * B["pay"] * B["load"] / 12, lambda: T(r"1\.3 ÷ 12 = ([\d,]+) USD per month", S))
check("§10 central fixed", fixed, lambda: L("| Central services |", 2, 0, S))
check("§10 central per cluster", pcp, lambda: L("| Central services |", 2, 1, S))
fte_cost = B["pay"] * B["load"] / 12
check("§10 unit cost per FTE", fte_cost, lambda: T(r"166,500 × 1\.3 ÷ 12 = ([\d,.]+) USD per month\. Spread", S))
check("§10 per FTE at N = 100", fte_cost / 100, lambda: T(r"Spread over the fleet: ([\d.]+) USD", S))
check("§10 per FTE at N = 10,000", fte_cost / 10000, lambda: T(r"and ([\d.]+) at N = 10,000 \|", S))
check("§10 hours per FTE month", B["hours_year"] / 12, lambda: T(r"2,080 ÷ 12 = ([\d.]+)\.", S))
for I in (LOW["I"], B["I"], HIGH["I"]):
    p = P(I=I)
    mins, A, T_, E = op_parts(p)
    key = "| %d |" % I if I != B["I"] else "| 20 (base) |"
    vals = (A, E, T_, mins, op(p), fleet_h[I], fleet_h[I] / SM4_BUDGET * 100, fleet_h[I] / (B["hours_year"] / 12))
    for ci, v in enumerate(vals, start=1):
        check("§10 table I=%d col %d" % (I, ci), v, lambda key=key, ci=ci: L(key, ci, 0, S))
check("§10 prose hours I = 5", fleet_h[5], lambda: T(r"fleet needs ([\d,]+) operator hours a month\. That is within", S))
check("§10 prose hours I = 20", fleet_h[20], lambda: T(r"At 20 incidents\*\* it needs ([\d,]+) hours", S))
check("§10 prose margin I = 20", SM4_BUDGET - fleet_h[20], lambda: T(r"within the budget by ([\d,]+) hours", S))
check("§10 prose hours I = 100", fleet_h[100], lambda: T(r"At 100 incidents\*\* it needs ([\d,]+) hours", S))
check("§10 prose multiple I = 100", fleet_h[100] / SM4_BUDGET, lambda: T(r"That is about ([\d.]+) times the budget", S))
budget_min = SM4_BUDGET * 60 / 10000
slope = B["in45"] * B["appr_min"] + B["in47"] * B["q"] * B["esc_min"]
tri_m = B["tri"] * WEEKS * B["tri_min"]
check("§10 budget minutes", budget_min, lambda: T(r"The SM-4 budget is ([\d.]+) min per cluster month", S))
check("§10 budget hours in prose", SM4_BUDGET, lambda: T(r"\(([\d,.]+) h × 60 ÷ 10,000\)", S))
check("§10 slope", slope, lambda: T(r"cluster month are ([\d.]+) × I \+", S))
check("§10 triage minutes", tri_m, lambda: T(r"× I \+ ([\d.]+) at base q", S))
check("§10 I at budget", (budget_min - tri_m) / slope, lambda: T(r"= ([\d.]+) incidents per cluster a month `", S))

# §11 utilisation
S = "## 11."
check("§11 local calls", B["I"] * B["q"] * (B["k2"] + B["k3"]), lambda: T(r"20 × 0\.3 × 2 = (\d+) calls a month", S))
check("§11 local seconds", util(B, "loc") * H * 3600, lambda: T(r"generates for (\d+) s a month", S))
check("§11 local U %", util(B, "loc") * 100, lambda: T(r"a month\. U = ([\d.]+)%\.", S))
check("§11 hosted calls", B["I"] * B["q"] * B["k2"], lambda: T(r"N_L2 = (\d+) calls a month", S))
check("§11 hosted calls allowlisted", B["I"] * B["q"] * B["a"] * B["k2"], lambda: T(r"a month, or ([\d.]+) if L2 serves", S))
check("§11 hosted seconds", util(B, "hos") * H * 3600, lambda: T(r"That is (\d+) s or", S))
check("§11 hosted seconds allowlisted", util(P(k2=B["k2"] * B["a"]), "hos") * H * 3600, lambda: T(r"That is \d+ s or (\d+) s\.", S))
check("§11 hosted U %", util(B, "hos") * 100, lambda: T(r"U = ([\d.]+)% or", S))
check("§11 hosted U % allowlisted", util(P(k2=B["k2"] * B["a"]), "hos") * 100, lambda: T(r"U = [\d.]+% or ([\d.]+)%\.", S))
check("§11 electricity line", B["W"] * B["pue"] * H / 1000 * B["kwh"], lambda: T(r"That line is at most ([\d.]+) USD", S))

# §12 break-even
S = "## 12."
check("§12 base gap", n_l3(B) * c_call(B), lambda: T(r"cheaper by N_L3 × c: ([\d.]+) USD", S))
qak = B["q"] * B["a"] * B["k3"]
for key, pin, pout in (("| Mid tier (Anthropic", 2.00, 10.00), ("| Small tier (Anthropic", 0.10, 0.50),
                       ("| Google Gemini 4 Carbon, from", 4.00, 20.00), ("| Google Gemini 3.8 Flash, until", 0.75, 3.75),
                       ("| Google Gemini 3.8 Flash, from", 1.50, 7.50)):
    c = c_call(B, pin, pout)
    check("§12 c %s" % key, c, lambda key=key: L(key, 1, 0, S))
    check("§12 N3* per 100 %s" % key, 100 / c, lambda key=key: L(key, 2, 0, S))
    check("§12 I* per 100 %s" % key, 100 / c / qak, lambda key=key: L(key, 3, 0, S))
for tier, (pin, pout) in (("Mid", MID), ("Small", SMALL)):
    for g, gname in ((P2 * H, "EKS g6.xlarge"), (P3 * H, "EKS g5.xlarge"), (gpu_omk, "OMK base")):
        key = "| %s | %s" % (tier, gname)
        n3 = g / c_call(B, pin, pout)
        istar = n3 / qak
        ustar = istar * B["q"] * (B["k2"] + B["k3"]) * B["Tout"] / B["R"] / (H * 3600) * 100
        check("§12 G_loc %s" % key, g, lambda key=key: L(key, 1, -1, S))
        check("§12 N3* max %s" % key, n3, lambda key=key: L(key, 2, 0, S))
        check("§12 I* max %s" % key, istar, lambda key=key: L(key, 3, 0, S))
        check("§12 U* %s" % key, ustar, lambda key=key: L(key, 4, 0, S))
check("§12 hosted audit increment", audit(B, "hos")[1] - audit(B, "loc")[1], lambda: T(r"which is ([\d.]+) GB per cluster at base", S))

# §13 sensitivity
S = "## 13."
for m, ci in (("loc", 3), ("hos", 4)):
    base13 = cell(B, m, 10000, True)
    check("§13 base %s" % m, base13, lambda m=m: T(r"Base: local ([\d.]+) USD, hosted ([\d.]+) USD", S, 1 if m == "loc" else 2))
    rows = (("| Incident frequency |", dict(I=LOW["I"]), dict(I=HIGH["I"]), {}),
            ("| GPU utilisation |", dict(pidle=0.0), {}, {}),
            ("| Telemetry volume |", dict(tel=LOW["tel"]), dict(tel=HIGH["tel"]), {}),
            ("| Cluster size |", dict(nodes=LOW["nodes"]), dict(nodes=HIGH["nodes"]), {}),
            ("| Operator time |", dict(opscale=0.5), dict(opscale=2.0), {}))
    for key, lo, hi, _ in rows:
        a_, b_ = cell(P(**lo), m, 10000, True), cell(P(**hi), m, 10000, True)
        check("§13 %s low %s" % (key, m), a_, lambda key=key, ci=ci: L(key, ci, 0, S))
        check("§13 %s high %s" % (key, m), b_, lambda key=key, ci=ci: L(key, ci, 1, S))
        check("§13 %s swing %s" % (key, m), abs(b_ - a_), lambda key=key, ci=ci: L(key, ci, 2, S))
a_, b_ = cell(P(Pin=SMALL[0], Pout=SMALL[1]), "hos", 10000, True), cell(B, "hos", 10000, True)
check("§13 model price low hosted", a_, lambda: L("| Model price, hosted L3", 4, 0, S))
check("§13 model price high hosted", b_, lambda: L("| Model price, hosted L3", 4, 1, S))
check("§13 model price swing hosted", b_ - a_, lambda: L("| Model price, hosted L3", 4, 2, S))
def no_effect_cell(substr, ci, sec):
    """The cell must read "No effect". It is then compared as 0.00, so the computed swing must round to 0 at 2 decimals."""
    text = cells(find_line(substr, sec))[ci]
    if text != "No effect":
        raise LocateError("cell %d of %r reads %r, not 'No effect'" % (ci, substr, text))
    return "0.00"


check("§13 model price no local effect", cell(P(Pin=SMALL[0], Pout=SMALL[1]), "loc", 10000) - cell(B, "loc", 10000),
      lambda: no_effect_cell("| Model price, hosted L3", 3, "## 13."))
check("§13 Draft 2 base local", cell(B2, "loc", 10000, True), lambda: T(r"Draft 2's base was ([\d.]+) and ([\d.]+)\.", S, 1))
check("§13 Draft 2 base hosted", cell(B2, "hos", 10000, True), lambda: T(r"Draft 2's base was ([\d.]+) and ([\d.]+)\.", S, 2))
def word_num(word):
    words = {"four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8"}
    if word not in words:
        raise LocateError("number word %r not recognised" % word)
    return words[word]


check("§13 EKS GPU over base OMK card", P2 * H / gpu_omk, lambda: word_num(T(r"an EKS GPU costs about (\w+) times the base OMK card", S)))
check("§13 operator alone low", op(P(I=LOW["I"])), lambda: T(r"Operator cost alone runs from ([\d.]+) to", S))
check("§13 operator alone high", op(P(I=HIGH["I"])), lambda: T(r"Operator cost alone runs from [\d.]+ to ([\d.]+) USD", S))
for pat, kw in ((r"IN-12 is (\d+) GB at 0\.2 GB", dict(tel=LOW["tel"])), (r"0\.2 GB of telemetry and (\d+) GB at 5 GB", dict(tel=HIGH["tel"])),
                (r"It is (\d+) GB at 5 nodes", dict(nodes=LOW["nodes"])), (r"and (\d+) GB at 200 nodes\. Telemetry", dict(nodes=HIGH["nodes"]))):
    check("§13 IN-12 case %s" % kw, in12(P(**kw), "loc"), lambda pat=pat: T(pat, S))
check("§13 electricity at idle 0 W, local base U", omk(P(pidle=0.0), "loc") - (gpu_omk - B["W"] * B["pue"] * H / 1000 * B["kwh"]),
      lambda: T(r"almost no electricity: ([\d.]+) USD", S))
check("§13 electricity line", B["W"] * B["pue"] * H / 1000 * B["kwh"], lambda: T(r"The swing is half the ([\d.]+) USD electricity line", S))
OTHER = (("| EKS share s |", dict(s=LOW["s"]), dict(s=HIGH["s"])),
         ("| Other in-cluster CPU", dict(in6=LOW["in6"], in8=LOW["in8"]), dict(in6=HIGH["in6"], in8=HIGH["in8"])),
         ("| EKS GPU type |", {}, dict(gpu=P3)),
         ("| OMK GPU assumptions", {k: LOW[k] for k in ("buy", "life", "W", "pue", "kwh", "maint")}, {k: HIGH[k] for k in ("buy", "life", "W", "pue", "kwh", "maint")}),
         ("| Loaded rate |", dict(pay=LOW["pay"], load=LOW["load"]), dict(load=HIGH["load"])),
         ("| Tokens per call, hosted L3 |", dict(Tin=LOW["Tin"], Tout=LOW["Tout"]), dict(Tin=HIGH["Tin"], Tout=HIGH["Tout"])),
         ("| q, a and k3 together |", dict(q=LOW["q"], a=LOW["a"], k3=LOW["k3"]), dict(q=HIGH["q"], a=HIGH["a"], k3=HIGH["k3"])),
         ("| k2, L2 calls per incident |", dict(k2=LOW["k2"]), dict(k2=HIGH["k2"])),
         ("| Central worker nodes |", dict(cn=LOW["cn"]), dict(cn=HIGH["cn"])),
         ("| Google later prices, by effective date (§4.2a) | Mid tier to Gemini 4 Carbon", {}, dict(Pin=4.00, Pout=20.00)),
         ("| Contract length L", {}, dict(L=HIGH["L"])))
for key, lo, hi in OTHER:
    for m, ci in (("loc", 2), ("hos", 3)):
        sw = abs(cell(P(**hi), m, 10000, True) - cell(P(**lo), m, 10000, True))
        check("§13 other %s %s" % (key, m), sw, lambda key=key, ci=ci: L(key, ci, 0, S))
check("§13 Carbon hosted L3 before", n_l3(B) * c_call(B), lambda: T(r"Hosted L3 rises from ([\d.]+) to", S))
check("§13 Carbon hosted L3 after", n_l3(B) * c_call(B, 4.00, 20.00), lambda: T(r"Hosted L3 rises from [\d.]+ to ([\d.]+) per cluster", S))
check("§13 Flash Dec", n_l3(B) * c_call(B, 0.75, 3.75), lambda: T(r"Hosted L3 is ([\d.]+), then", S))
check("§13 Flash Jan", n_l3(B) * c_call(B, 1.50, 7.50), lambda: T(r"Hosted L3 is [\d.]+, then ([\d.]+) per cluster", S))
check("§13 contract central before", central(B, 10000)[2], lambda: T(r"Central storage rises from ([\d,.]+) to", S))
check("§13 contract central after", central(P(L=HIGH["L"]), 10000)[2], lambda: T(r"Central storage rises from [\d,.]+ to ([\d,.]+) for", S))
check("§13 contract sink before", sink(B), lambda: T(r"EKS sink from ([\d.]+) to", S))
check("§13 contract sink after", sink(P(L=HIGH["L"])), lambda: T(r"EKS sink from [\d.]+ to ([\d.]+) per cluster", S))
big = cell(P(nodes=HIGH["nodes"]), "loc", 10000)
big_ref = P4[0] * H + 200 * P1[1] * H
check("§13 200 nodes before operator", big, lambda: T(r"costs ([\d,.]+) USD per cluster before operator time", S))
check("§13 200 nodes share", big / big_ref * 100, lambda: T(r"which is ([\d.]+)% of the", S))
check("§13 200 nodes IN-12", in12(P(nodes=HIGH["nodes"]), "loc"), lambda: T(r"\(IN-12 = (\d+) GB\)", S))

# §14 key custody
S = "## 14."
KMS_BASE = r"10 \+ 2 × N at one cluster per tenant: ([\d,]+) at N = 100, ([\d,]+) at N = 10,000"
KMS_FIVE = r"\| ([\d,]+) at N = 100, ([\d,]+) at N = 10,000 \| Sensitivity"
for g, N in ((1, 100), (2, 10000)):
    check("§14 KMS base N=%d" % N, (B["keys"] + B["tenant_keys"] * N / B["cpt"]) * P10, lambda g=g: T(KMS_BASE, S, g))
    check("§14 KMS five per tenant N=%d" % N, (B["keys"] + B["tenant_keys"] * N / 5) * P10, lambda g=g: T(KMS_FIVE, S, g))
check("§14 CloudHSM per HSM", P12 * H, lambda: T(r"([\d,.]+) per HSM\. HSM count", S))

# §16, §17 and the summary
S = "## 16."
check("§16 lease low", LEASES * KMS_LOW / 10000, lambda: T(r"Outside the eight cells: ([\d.]+) to", S))
check("§16 lease high", LEASES * P11 / 10000, lambda: T(r"Outside the eight cells: [\d.]+ to ([\d.]+) USD", S))
check("§16 21st node agent and actuator", (B["in5"] + B["in6"]) * VCPU * H, lambda: T(r"F-1 would add ([\d.]+) USD", S))
check("§16 21st node disk", B["disk_node"] * P5, lambda: T(r"plus ([\d.]+) for 2 GB of disk", S))
check("§16 hosted audit increment", est_h - est_l, lambda: T(r"Hosted mode adds ([\d.]+) GB at base", S))
check("§16 contract 60 months effect", cell(P(L=HIGH["L"]), "loc", 10000) - cell(B, "loc", 10000), lambda: T(r"60 months adds ([\d.]+) USD", S))
check("§16 lease signatures", LEASES, lambda: T(r"\(([\d,]+) per cluster a month\)", S))
S = "## 17."
check("§17 GiB understatement", 20 * (2 * 2 ** 30 / 1e9 - 2) * P5, lambda: T(r"understates cost by ([\d.]+) USD", S))
check("§17 boundary effect", BOUNDARY_EFFECT, lambda: T(r"boundary would add ([\d.]+) USD", S))
check("§17 90 days in months", B["tel_days"] * 24 / H, lambda: T(r"converted to ([\d.]+) months", S))
S = "## Summary"
check("Summary local 10,000", cell(B, "loc", 10000), lambda: T(r"is ([\d.]+) USD a month in local GPU mode", S))
check("Summary hosted 10,000", cell(B, "hos", 10000), lambda: T(r"and ([\d.]+) USD a month in hosted mode", S))
check("Summary local 100", cell(B, "loc", 100), lambda: T(r"the figures are ([\d.]+) and", S))
check("Summary hosted 100", cell(B, "hos", 100), lambda: T(r"the figures are [\d.]+ and ([\d.]+) USD", S))
check("Summary hosted L3", n_l3(B) * c_call(B), lambda: T(r"L3 API calls of ([\d.]+) USD", S))
check("Summary fleet hours", fleet_h[20], lambda: T(r"needs ([\d,]+) operator hours", S))
check("Summary share of budget", fleet_h[20] / SM4_BUDGET * 100, lambda: T(r"hours a month, ([\d.]+)% of", S))
check("Summary SM-4 budget", SM4_BUDGET, lambda: T(r"budget of ([\d,]+) hours", S))
check("Summary I at budget", (budget_min - tri_m) / slope, lambda: T(r"Above about ([\d.]+) incidents", S))
gpu_tot, gpu_lines = fleet(B, "loc", 10000)
check("Summary GPU per cluster, local 10,000", gpu_lines["gpu"] / 10000, lambda: T(r"per cluster cost: ([\d.]+) of [\d.]+ USD in local mode", S))
check("Summary GPU bullet total, local 10,000", gpu_tot / 10000, lambda: T(r"per cluster cost: [\d.]+ of ([\d.]+) USD in local mode", S))
check("Summary GPU share %", gpu_lines["gpu"] / gpu_tot * 100, lambda: T(r"GPU is about (\d+)% of the per cluster cost", S))
check("Summary GPU utilisation %", util(B, "loc") * 100, lambda: T(r"It runs about ([\d.]+)% of the time", S))
s_swing = abs(cell(P(s=HIGH["s"]), "loc", 10000, True) - cell(P(s=LOW["s"]), "loc", 10000, True))
check("§18 CM-Q6 fleet-mix swing", s_swing, lambda: T(r"It moves every cell by up to ([\d.]+) USD per cluster", "## 18."))
check("§19 fleet-mix swing", s_swing, lambda: T(r"moves both modes by up to (\d+) USD per cluster", "## 19."))


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------
def fmt(v):
    return ("%.6f" % v).rstrip("0").rstrip(".")


fails = 0
for ok, name, computed, shown in RESULTS:
    fails += not ok
    print("%s  %-60s computed=%-18s document=%s" % ("PASS" if ok else "FAIL", name, fmt(computed), shown))
print()
print("%d checks, %d PASS, %d FAIL" % (len(RESULTS), len(RESULTS) - fails, fails))
sys.exit(1 if fails else 0)
