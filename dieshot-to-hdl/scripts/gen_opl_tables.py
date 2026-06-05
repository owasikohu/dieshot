#!/usr/bin/env python3
"""Generate OPL-family log-sin and exp tables from their MATHEMATICAL definitions
(so an FM operator can be built without copying any core's table data).
  logsin[i] = round(-log2(sin((i+0.5)*pi/512)) * 256)   for i in 0..255  (12-bit)
  exp[i]    = round((2^(i/256) - 1) * 1024)              for i in 0..255  (10-bit)
Operator synthesis: total = logsin[quarter] + atten ; out_mag = ((exp[(total&0xFF)^0xFF]
+1024) >> (total>>8)) >> 1 ; sign from phase MSB ; mirror from next bit.
Usage: python gen_opl_tables.py <outdir>
"""
import math, os, sys

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    logsin = [round(-math.log2(math.sin((i + 0.5) * math.pi / 512)) * 256) for i in range(256)]
    expt   = [round((2 ** (i / 256) - 1) * 1024) for i in range(256)]
    with open(f"{out}/logsin.hex", "w") as f:
        f.write("\n".join(f"{v:03x}" for v in logsin) + "\n")
    with open(f"{out}/exp.hex", "w") as f:
        f.write("\n".join(f"{v:03x}" for v in expt) + "\n")
    print(f"wrote {out}/logsin.hex (max {max(logsin)}) and {out}/exp.hex")
    print("operator: out = sign? -mag : mag ;  mag=((exp[(t&255)^255]+1024)>>(t>>8))>>1 ; t=logsin[q]+atten")

if __name__ == "__main__":
    main()
