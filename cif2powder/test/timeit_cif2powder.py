#!/usr/bin/env python3
import time
t0 = time.perf_counter()
import sys
from pathlib import Path
t1 = time.perf_counter()
import numpy as np
t2 = time.perf_counter()
from pymatgen.core import Structure
from pymatgen.analysis.diffraction.xrd import XRDCalculator

t3 = time.perf_counter()
WAVELENGTH = "CuKa"        # or 1.5406 for Kα1 only
TT_MIN, TT_MAX = 5.0, 90.0
STEP = 0.01
FWHM = 0.08                # degrees; adjust to your instrument
ETA = 0.5                  # pseudo-Voigt mixing (0=Gauss, 1=Lorentz)

def pseudo_voigt(x, x0, fwhm, eta):
    sigma = fwhm / (2 * np.sqrt(2 * np.log(2)))
    gamma = fwhm / 2
    G = np.exp(-0.5 * ((x - x0) / sigma) ** 2)
    L = 1 / (1 + ((x - x0) / gamma) ** 2)
    return eta * L + (1 - eta) * G

def simulate(cif_path):
    cif_path = Path(cif_path)
    try:
        struct = Structure.from_file(cif_path)
    except Exception as e:
        print(f"[skip] {cif_path.name}: {e}")
        return
    xrd = XRDCalculator(wavelength=WAVELENGTH)
    pat = xrd.get_pattern(struct, two_theta_range=(TT_MIN, TT_MAX))
    x = np.arange(TT_MIN, TT_MAX, STEP)
    y = np.zeros_like(x)
    for tt, I in zip(pat.x, pat.y):
        y += I * pseudo_voigt(x, tt, FWHM, ETA)
    y *= 100.0 / y.max()
    out = cif_path.with_suffix(".xy")
    header = f"# {cif_path.name}  CuKa  fwhm={FWHM}  eta={ETA}"
    np.savetxt(out, np.column_stack([x, y]), fmt="%.4f  %.4f", header=header)
    print(f"[ok]   {cif_path.name} -> {out.name}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: cif2xy.py file1.cif [file2.cif ...]")
        sys.exit(1)
    for f in sys.argv[1:]:
        simulate(f)
    t4 = time.perf_counter()
    with open(Path(sys.argv[0]).parent / "timing.log", "a") as log:
        log.write(f"{Path(sys.argv[0]).name}  stdlib:{t1-t0:.2f}  s \n numpy:{t2-t1:.2f} s\n  pymatgen_core:{t3-t2:.2f} s \n  pymatgen_xrd: {t4-t3:.2f}\n")