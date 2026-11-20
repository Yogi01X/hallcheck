# -*- coding: utf-8 -*-
"""CLI for hallcheck (mirrors the original q1d_hall.py interface).

    hallcheck check                       built-in self-tests
    hallcheck analyze --Rh 5.32e-9 [--dRh ..] [--sigma ..]
                        [--polymer PBTTT | --a .. --b .. --c .. | --nmax ..]
                                        single Hall point (+ optional 2D check)
    hallcheck batch input.csv [-o out.csv] [--polymer PBTTT]
                                        batch validation of literature CSV
    hallcheck curve [-o q1d_curve.png] [--no-2d]
                                        diagnostic R_H(h) and error-factor plot
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import numpy as np

from . import model
from .selfcheck import run_checks
from .record import assess_record
from ._io import assess_files, failure
from . import __version__


def _resolve_nref(args):
    if getattr(args, "nmax", None):
        return args.nmax * 1e6
    a = getattr(args, "a", None)
    b = getattr(args, "b", None)
    c = getattr(args, "c", None)
    if any(v is not None for v in (a, b, c)):
        return model.resolve_n_ref(a=a, b=b, c=c)
    if getattr(args, "polymer", None):
        return model.resolve_n_ref(preset=args.polymer)
    raise SystemExit("error: provide --polymer, --a/--b/--c, or --nmax")


def cmd_analyze(args):
    n_ref = _resolve_nref(args)
    r = model.assess(args.Rh, n_ref, dRH=args.dRh, sigma=args.sigma,
                     label=args.label or "")
    print(model.fmt_point(r, n_ref))
    if args.check2d:
        abc = _structure(args)
        n2d = model.n_2d_inversion(args.Rh, args.ratio, n_ref, **abc)
        dev = abs(n2d - r["n_q1d"]) / r["n_q1d"] * 100
        print("  --- 2D numeric cross-check (ty/tx = %.3g) ---" % args.ratio)
        print("  n_2D            = %.3e cm^-3 (deviation from Q1D %.1f%%)"
              % (n2d / 1e6, dev))


def cmd_batch(args):
    rows_out = []
    failed = False
    with open(args.csv, newline="", encoding="utf-8-sig") as fh:
        for index, row in enumerate(csv.DictReader(fh), start=1):
            k = {key.strip().lower(): (value.strip() if value else "") for key, value in row.items() if key}
            label = k.get("label") or "row_%d" % index
            try:
                hall = {"RH_m3_C": k.get("rh") or None}
                for key, target in (("drh", "dRH_m3_C"), ("sigma", "sigma_S_cm")):
                    if k.get(key):
                        hall[target] = k[key]
                if any(k.get(v) for v in ("a", "b", "c")):
                    hall["structure_A"] = {v: k.get(v) or None for v in ("a", "b", "c")}
                opt = {"material_preset": args.polymer, "n_ref_cm3": args.nmax,
                       "carrier_type": args.carrier_type,
                       "transport_regime": args.transport_regime,
                       "band_model": args.band_model, "allow_above_half": args.allow_above_half}
                if not hall.get("structure_A") and any(v is not None for v in (args.a, args.b, args.c)):
                    hall["structure_A"] = dict(a=args.a, b=args.b, c=args.c)
                record = {"record_id": label, "measurement": {"technique": "hall"},
                          "hall": hall, "analysis_options": opt}
                report = assess_record(record)
            except (ValueError, TypeError) as exc:
                report = failure(label, str(exc), "hallcheck", __version__)
            e = report["extracted"]
            rows_out.append(dict(label=label, RH=k.get("rh"), n_conv_cm3=e.get("n_conv_cm3"),
                                 n_Q1D_cm3=e.get("n_q1d_cm3"), charge_per_monomer=e.get("charges_per_site"),
                                 overestimation_factor=e.get("overestimation_factor"),
                                 mu_conv=e.get("mu_conv_cm2_Vs"), mu_Q1D=e.get("mu_q1d_cm2_Vs"),
                                 verdict=report["verdict"], recommended=report["corrected"] is not None,
                                 flags=" | ".join(c["id"] + ":" + c["flag"] for c in report["checks"])))
            failed |= report["verdict"] == "INVALID DATA"
            print(label + ": " + report["verdict"])
    if not rows_out:
        return 2
    if args.o:
        target = Path(args.o)
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.resolve() == Path(args.csv).resolve():
            raise ValueError("output must not overwrite input CSV")
        with target.open("w", newline="", encoding="utf-8-sig") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows_out[0]))
            writer.writeheader()
            writer.writerows(rows_out)
    return 1 if failed else 0


def cmd_curve(args):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    n_ref = _resolve_nref(args) if (args.polymer or args.nmax or
                                    (args.a and args.b and args.c)) \
        else model.site_density(13.5, 3.7, 20.2)
    h = np.linspace(0.05, 1.5, 400)
    n = h * n_ref
    RH_q1d = np.array([model.RH_from_n(ni, n_ref) for ni in n])

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    ax = axes[0]
    ax.plot(h, RH_q1d / 1e-9, "k-", lw=2, label="Q1D analytic")
    if not args.no_2d:
        for ratio, color in [(0.2, "tab:blue"), (0.5, "tab:green"),
                             (1.0, "tab:red")]:
            hs = np.linspace(0.05, 1.3, 26)
            abc = _structure(args)
            RHn = [model.RH_2D_numeric(hi, ratio, **abc) / 1e-9 for hi in hs]
            ax.plot(hs, RHn, "o--", ms=4, color=color,
                    label="2D numeric $t_y/t_x$=1:%g" % (1 / ratio))
    ax.axhline(0, color="gray", lw=0.6)
    ax.axvline(1.0, color="gray", ls=":", lw=0.8)
    ax.set_xlabel("Filling level (charges per monomer)")
    ax.set_ylabel(r"$R_H$  ($10^{-9}$ m$^3$ C$^{-1}$)")
    ax.set_title("Q1D vs 2D tight-binding $R_H(h)$  (cf. fig. S14)")
    ax.set_ylim(-8, 14)
    ax.legend(fontsize=8)

    ax2 = axes[1]
    hs2 = np.linspace(0.02, 0.999, 300)
    x = np.pi * hs2 / 2
    over = np.tan(x) / x
    ax2.semilogy(hs2, over, "k-", lw=2)
    for frac in (1.2, 2.0, 10.0):
        idx = np.argmin(np.abs(over - frac))
        ax2.plot(hs2[idx], over[idx], "o", color="tab:red")
        ax2.annotate("h=%.3g: overestimated %.3gx" % (hs2[idx], frac),
                     (hs2[idx], over[idx]), textcoords="offset points",
                     xytext=(8, 6), fontsize=8)
    ax2.set_xlabel("Filling level h = n / n$_{ref}$ (charges per monomer)")
    ax2.set_ylabel(r"Overestimation factor $\tan(x)/x$")
    ax2.set_title(r"Systematic error of conventional $R_H=1/(nq)$")
    fig.tight_layout()
    fig.savefig(args.o, dpi=200)
    print("figure saved: %s" % args.o)


def cmd_check(args):
    results = run_checks()
    for r in results:
        status = "PASS" if r["passed"] else "FAIL"
        print("[%s] %s %s" % (status, r["name"], r["detail"]))
    ok = all(r["passed"] for r in results)
    print("\nself-check %s" % ("passed ✔" if ok else "FAILED ✘"))
    sys.exit(0 if ok else 1)


def _structure(args):
    values = (getattr(args, "a", None), getattr(args, "b", None), getattr(args, "c", None))
    if any(v is not None for v in values):
        if any(v is None for v in values):
            raise ValueError("2D calculation needs all of a,b,c")
        return dict(zip(("a_A", "b_A", "c_A"), values))
    if getattr(args, "polymer", None):
        p = model.PRESETS[args.polymer.upper()]
        return dict(a_A=p["a"], b_A=p["b"], c_A=p["c"])
    if getattr(args, "nmax", None):
        raise ValueError("2D calculation requires explicit a,b,c or a material preset, not density alone")
    return {}


def main(argv=None):
    # Windows consoles default to cp1252; force UTF-8 for '≈'/CJK output
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(
        description="hallcheck: Q1D tight-binding Hall re-extraction and "
                    "literature reliability screening for highly doped "
                    "conducting polymers (Ma et al., Sci. Adv. 12, eaej6501, "
                    "2026)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add_struct(p):
        p.add_argument("--polymer", help="built-in material (e.g. PBTTT)")
        p.add_argument("--a", type=float, help="backbone repeat length (Å)")
        p.add_argument("--b", type=float, help="pi-pi stacking distance (Å)")
        p.add_argument("--c", type=float, help="lamellar distance (Å)")
        p.add_argument("--nmax", type=float,
                       help="site density (cm^-3), highest priority")

    p1 = sub.add_parser("analyze", help="assess a single Hall data point")
    p1.add_argument("--Rh", type=float, required=True, help="R_H (m^3/C)")
    p1.add_argument("--dRh", type=float, help="R_H uncertainty (m^3/C)")
    p1.add_argument("--sigma", type=float, help="conductivity (S/cm) for mu")
    p1.add_argument("--label", help="entry label")
    p1.add_argument("--check2d", action="store_true",
                    help="cross-check with the 2D numeric model (needs --ratio)")
    p1.add_argument("--ratio", type=float, default=1.0, help="ty/tx, default 1")
    add_struct(p1)
    p1.set_defaults(func=cmd_analyze)

    p2 = sub.add_parser("batch",
                        help="batch validation of CSV "
                             "(columns: label,RH[,dRH][,sigma][,a,b,c])")
    p2.add_argument("csv", help="input CSV path")
    p2.add_argument("-o", help="output CSV path")
    p2.add_argument("--carrier-type", choices=("hole", "electron"))
    p2.add_argument("--transport-regime", choices=("metallic", "near_metallic", "hopping", "strongly_activated"))
    p2.add_argument("--band-model", choices=("q1d_single_band", "other"))
    p2.add_argument("--allow-above-half", action="store_true")
    add_struct(p2)
    p2.set_defaults(func=cmd_batch)

    p3 = sub.add_parser("curve",
                        help="plot R_H(filling) and error-factor diagnostics")
    p3.add_argument("-o", default="q1d_curve.png", help="output image path")
    p3.add_argument("--no-2d", action="store_true",
                    help="analytic curve only, skip 2D numeric")
    add_struct(p3)
    p3.set_defaults(func=cmd_curve)

    p4 = sub.add_parser("check", help="built-in self-checks (paper values)")
    p4.set_defaults(func=cmd_check)

    p5 = sub.add_parser("assess", help="assess a JSON record or directory using the OECheck report contract")
    p5.add_argument("input")
    p5.add_argument("-o", "--output")
    p5.set_defaults(func=lambda a: assess_files(a.input, a.output, assess_record, "hallcheck", __version__))
    args = ap.parse_args(argv)
    try:
        return args.func(args) or 0
    except (ValueError, OSError, KeyError) as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
