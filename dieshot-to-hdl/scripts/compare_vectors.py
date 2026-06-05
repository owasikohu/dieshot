#!/usr/bin/env python3
"""Phase-4 helper (ANY chip): diff a DUT's output vectors against golden expected
vectors and report match %. Works for register dumps, ALU results, decoder maps,
instruction traces, ROM read-backs, FSM outputs, audio samples, etc.

Each file is one record per line. A line may have multiple whitespace-separated
fields; comparison is field-wise. Values parse as int (supports 0x.. hex) when
possible, else string. Use --tol for numeric tolerance (e.g. approximate models).

Usage:
  python compare_vectors.py dut.txt golden.txt [--tol 0] [--max-show 20]
Exit code 0 if all match (within tol), 1 otherwise.
"""
import argparse, sys

def parse(tok):
    try:
        return ("n", int(tok, 0))
    except ValueError:
        return ("s", tok)

def load(path):
    rows = []
    for ln in open(path):
        ln = ln.split("#", 1)[0].strip()
        if ln:
            rows.append([parse(t) for t in ln.split()])
    return rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dut"); ap.add_argument("golden")
    ap.add_argument("--tol", type=float, default=0.0)
    ap.add_argument("--max-show", type=int, default=20)
    a = ap.parse_args()
    D, G = load(a.dut), load(a.golden)
    n = min(len(D), len(G))
    if len(D) != len(G):
        print(f"WARN: length mismatch dut={len(D)} golden={len(G)}; comparing first {n}")
    ok = 0; shown = 0
    for i in range(n):
        d, g = D[i], G[i]
        match = len(d) == len(g)
        if match:
            for (dt, dv), (gt, gv) in zip(d, g):
                if dt == "n" and gt == "n":
                    if abs(dv - gv) > a.tol: match = False; break
                elif dv != gv:
                    match = False; break
        if match:
            ok += 1
        elif shown < a.max_show:
            shown += 1
            print(f"  MISMATCH line {i+1}: dut={[v for _,v in d]} golden={[v for _,v in g]}")
    pct = 100.0 * ok / n if n else 0.0
    print(f"\nmatch: {ok}/{n} ({pct:.2f}%)  tol={a.tol}")
    sys.exit(0 if ok == n and len(D) == len(G) else 1)

if __name__ == "__main__":
    main()
