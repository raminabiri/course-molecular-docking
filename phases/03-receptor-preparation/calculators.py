"""Standalone replacements of the educational chat calculators (not the original widgets)."""
import math
import argparse

def bfactor(b):
    if b < 0:
        raise ValueError("B must be nonnegative")
    u = b / (8 * math.pi**2)
    return u, math.sqrt(u)

def protonated(ph, pka):
    return 100 / (1 + 10 ** (ph - pka))

def grid(spans, margin):
    if min(spans) <= 0 or margin < 0:
        raise ValueError("Positive spans and non-negative margin required")
    size = tuple(s + 2 * margin for s in spans)
    return size, math.prod(size)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--b", type=float, default=25)
    p.add_argument("--ph", type=float, default=7.4)
    p.add_argument("--pka", type=float, default=6.0)
    p.add_argument("--span", type=float, nargs=3, default=[10, 8, 7])
    p.add_argument("--margin", type=float, default=5)
    args = p.parse_args()
    print("Uiso and 1D RMS:", bfactor(args.b))
    print("Protonated %:", protonated(args.ph, args.pka))
    print("Grid size and volume:", grid(args.span, args.margin))
    for name, pk in [("Asp1",3.8),("Asp2",8.1),("His1",5.5),("His2",7.8),("Lys1",10.4)]:
        print(name, protonated(args.ph, pk))
