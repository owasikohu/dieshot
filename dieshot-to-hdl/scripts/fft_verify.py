#!/usr/bin/env python3
"""Phase-4 helper: independent spectral check of an audio core's output.
Reads decimal samples (one per line) dumped by a Verilog testbench, runs an FFT,
prints the strongest peaks, and writes a WAV for an audible check. Optionally
checks that peaks appear at frequencies YOU predict from your own PG formula
(non-circular: the expectation comes from your math, not from any reference core).

Usage:
  python fft_verify.py samples.txt [sample_rate] [--expect-bins b1,b2,...] [--wav out.wav]
"""
import argparse, numpy as np, wave

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("samples"); ap.add_argument("sr", nargs="?", type=int, default=49716)
    ap.add_argument("--expect-bins", default="")
    ap.add_argument("--wav", default="out.wav")
    a = ap.parse_args()
    x = np.loadtxt(a.samples).astype(float); x -= x.mean()
    N = len(x)
    X = np.abs(np.fft.rfft(x * np.hanning(N)))
    top = sorted(np.argsort(X)[-10:])
    print(f"{N} samples @ {a.sr} Hz ({N/a.sr:.2f}s). Top FFT bins (bin: ~Hz):")
    for b in top:
        print(f"  bin {b:5d} ~ {b*a.sr/N:8.1f} Hz   amp {X[b]/X.max():.2f}")
    if a.expect_bins:
        print("expected-bin check:")
        ok = 0; exp = [float(s) for s in a.expect_bins.split(",")]
        for e in exp:
            lo, hi = int(e-2), int(e+3); loc = lo + int(np.argmax(X[lo:hi]))
            hit = X[loc] > 0.2*X.max(); ok += hit
            print(f"  expect bin~{e:6.1f} -> peak@{loc} amp {X[loc]/X.max():.2f} {'OK' if hit else 'miss'}")
        print(f"  {ok}/{len(exp)} expected tones present")
    y = (x/(np.max(np.abs(x))+1)*0.92*32767).astype(np.int16)
    w = wave.open(a.wav, "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(a.sr)
    w.writeframes(y.tobytes()); w.close()
    print(f"wrote {a.wav}")

if __name__ == "__main__":
    main()
