# -*- coding: utf-8 -*-
"""Q1D tight-binding Hall model — physics core of hallcheck.

Model source: Ma, Ren, Fan, Hoek & Sirringhaus, "Interpreting the Hall
effect of highly doped conducting polymers", Sci. Adv. 12, eaej6501 (2026).
DOI: 10.1126/sciadv.aej6501

Two-dimensional tight-binding dispersion (Q1D limit t_x >> t_y):

    eps(kx, ky) = -2 tx cos(kx a) - 2 ty cos(ky b)

Boltzmann transport in the low-field limit gives the analytic Hall
coefficient:

    R_H = 1/(n q) * f,   f = x / tan(x),   x = k_F a
    k_F = (pi/2) b c n_3D

with a = backbone repeat length, b = pi-pi stacking distance,
c = lamellar distance. Defining the site density n_ref = 1/(a b c)
(carrier density at one charge per monomer), n_3D = (2 n_ref / pi) x, so

    R_H = pi / (2 n_ref q tan x)          -> inversion (core of hallcheck):
    x   = arctan( pi / (2 n_ref q R_H) )  (R_H > 0, p-type branch)
    x   = arctan(...) + pi                (R_H < 0, above half filling)
    n   = (2 n_ref / pi) x
    mu  = sigma / (n q)

Limits: x -> 0 recovers the conventional R_H = 1/(nq); x -> pi/2 is half
filling (one charge per monomer) where R_H crosses zero; the conventional
formula overestimates n by tan(x)/x, diverging near half filling.

Uncertainty propagation: |dn/dR_H| = 1 / (q (R_H^2 + C^2)),
C = pi/(2 n_ref q).

Robustness (paper Suppl. Disc. 3, numerically verified here): at
t_y/t_x = 1:5 the analytic Q1D result is essentially exact; even for the
fully isotropic 2D model the inverted n deviates from Q1D by < 20% while
the conventional formula errs by > 1000%. Hence the model also applies to
spin-cast, randomly oriented films.

Units: R_H in m^3/C (1 m^3/C = 1e6 cm^3/C); sigma in S/cm; structure
lengths a, b, c in Angstrom; n in m^-3 internally, cm^-3 in reports.
"""

from __future__ import annotations

import math

import numpy as np

# numpy 2.x: np.trapezoid; 1.x: np.trapz
if not hasattr(np, "trapezoid"):
    np.trapezoid = np.trapz

E_CHARGE = 1.602176634e-19   # C
HBAR = 1.054571817e-34       # J s

# Built-in structural parameters (a: backbone repeat, b: pi-pi stacking,
# c: lamellar distance, Angstrom). PBTTT from Ma et al. Sci. Adv. 2026
# (refs 4, 20, 23: Jacobs JACS 2022; Northrup PRB 2007; McCulloch
# Nat. Mater. 2006). Other materials: pass a/b/c or n_ref explicitly.
PRESETS = {
    "PBTTT": dict(a=13.5, b=3.7, c=20.2,
                  note="ribbon/terrace phase PBTTT-C12 (Ma et al. Sci. Adv. 2026)"),
}


# ============================ analytic model ===============================

def site_density(a_A, b_A, c_A):
    """n_ref = 1/(a*b*c) in m^-3 (one charge per monomer)."""
    return 1.0 / (a_A * b_A * c_A * 1e-30)


def C_const(n_ref):
    """Inversion constant C = pi/(2 n_ref q) in m^3/C."""
    return math.pi / (2.0 * n_ref * E_CHARGE)


def x_from_RH(RH, n_ref):
    """Dimensionless Fermi wavevector x = k_F a in (0, pi) from R_H."""
    if RH == 0:
        return math.pi / 2.0
    x = math.atan(C_const(n_ref) / RH)
    if RH < 0:           # branch above half filling (n-type Hall)
        x += math.pi
    return x


def n_q1d(RH, n_ref):
    """Q1D inversion: R_H -> carrier density (m^-3)."""
    return (2.0 * n_ref / math.pi) * x_from_RH(RH, n_ref)


def RH_from_n(n, n_ref):
    """Forward: n -> R_H (m^3/C). n in (0, 2 n_ref)."""
    x = math.pi * n / (2.0 * n_ref)
    return math.pi / (2.0 * n_ref * E_CHARGE * math.tan(x))


def n_conv(RH):
    """Conventional formula n = 1/(q |R_H|)."""
    return 1.0 / (E_CHARGE * abs(RH))


def filling_factor(x):
    """f = x/tan(x)."""
    return x / math.tan(x)


def dn_dRH(RH, n_ref):
    """|dn/dR_H| = 1/(q (R_H^2 + C^2)) for uncertainty propagation."""
    C = C_const(n_ref)
    return 1.0 / (E_CHARGE * (RH * RH + C * C))


def mobility(sigma_Scm, n_m3):
    """mu = sigma/(n q) in cm^2 V^-1 s^-1."""
    sigma_SI = sigma_Scm * 100.0
    return sigma_SI / (n_m3 * E_CHARGE) * 1e4


def resolve_n_ref(a=None, b=None, c=None, n_ref_cm3=None, preset=None):
    """Resolve the site density from CLI/database-style inputs.

    Priority: n_ref_cm3 > preset > (a, b, c). Returns n_ref in m^-3.
    """
    if n_ref_cm3:
        return n_ref_cm3 * 1e6
    if preset:
        p = PRESETS[preset.upper()]
        return site_density(p["a"], p["b"], p["c"])
    if a and b and c:
        return site_density(a, b, c)
    raise ValueError("need preset, a/b/c, or n_ref_cm3 to set the site density")


# ============================ reliability assessment =======================

def assess(RH, n_ref, dRH=None, sigma=None, label=""):
    """Q1D re-extraction + reliability flags for one (R_H[, sigma]) point.

    Returns a dict with extracted quantities and `flags`, a list of
    (severity, message) with severity in the OECheck vocabulary
    OK / NOTE / WARN / FAIL.
    """
    x = x_from_RH(RH, n_ref)
    f = filling_factor(x)
    n = n_q1d(RH, n_ref)
    nc = n_conv(RH)
    h = n / n_ref                      # charges per monomer (1 = half filling)
    over = 1.0 / f                     # conventional overestimation = tan(x)/x

    r = dict(label=label, RH=RH, x=x, f=f, n_q1d=n, n_conv=nc,
             filling=h, overestimation=over, flags=[])

    if dRH is not None:
        r["dn"] = dn_dRH(RH, n_ref) * dRH
        r["rel_dn"] = r["dn"] / n

    if sigma is not None:
        r["mu_q1d"] = mobility(sigma, n)
        r["mu_conv"] = mobility(sigma, nc)

    flags = r["flags"]
    if RH < 0:
        # sign-change region: the conventional formula is inapplicable
        r["overestimation"] = float("nan")
        flags.append(("FAIL",
                      "R_H<0: above half filling (Q1D gives %.2f charges/monomer), "
                      "n-type Hall observed. Conventional n=1/(q|RH|)=%.2e cm^-3 "
                      "corresponds to %.1f charges/monomer - unphysical"
                      % (h, nc / 1e6, nc / n_ref)))
    else:
        # 1) does the conventional formula exceed the 1 charge/monomer limit?
        if nc > n_ref:
            flags.append(("FAIL",
                          "conventional n=1/(qRH) gives %.2e cm^-3 (%.2f "
                          "charges/monomer), above the site-density limit of 1 "
                          "charge/monomer - unphysical, Q1D correction required"
                          % (nc / 1e6, nc / n_ref)))
        # 2) magnitude of the conventional-formula error
        if over >= 2.0:
            flags.append(("FAIL",
                          "conventional formula overestimates n by %.1fx "
                          "(filling factor f=%.3f, near half filling)"
                          % (over, f)))
        elif over >= 1.2:
            flags.append(("WARN",
                          "conventional formula overestimates n by %.1fx "
                          "(f=%.3f); doping is in the band-filling regime, "
                          "use Q1D extraction" % (over, f)))
        elif over >= 1.05:
            flags.append(("NOTE",
                          "conventional formula overestimates by %.0f%%, at "
                          "the acceptable margin (f=%.3f)"
                          % ((over - 1) * 100, f)))
        else:
            flags.append(("OK",
                          "low-filling regime (f=%.3f); Q1D reduces to the "
                          "conventional formula, original extraction reliable"
                          % f))
    if 0.8 <= h <= 1.2:
        flags.append(("NOTE",
                      "carrier density near half filling (%.2f charges/monomer); "
                      "R_H is close to zero and the inversion is extremely "
                      "sensitive to R_H errors" % h))
    # 3) ill-conditioned inversion
    if dRH is not None and r.get("rel_dn", 0) > 0.5:
        flags.append(("WARN",
                      "relative uncertainty %.0f%% > 50%% for the given dRH; "
                      "not usable for quantitative density"
                      % (r["rel_dn"] * 100)))
    # 4) physical consistency: n cannot exceed 2 charges/monomer (full band)
    if h >= 2.0:
        flags.append(("FAIL",
                      "inverted density reaches the full-band limit (2 "
                      "charges/monomer); data or structural parameters are "
                      "likely wrong"))
    return r


# ==================== 2D numeric model (anisotropy test) ===================
# General t_y/t_x has no analytic solution: integrate over the 2D BZ
# (paper Suppl. Disc. 3, fig. S14). Constant-tau Boltzmann integrals:
#   sxx ∝ ∫ vx^2 (-df/dE) d^2k ; syy ∝ ∫ vy^2 (-df/dE) d^2k
#   sxy ∝ q^3 B tau^2 / hbar^2 ∫ (vx^2 E_yy + vy^2 E_xx)(-df/dE) d^2k
#   R_H(3D) = c * sxy / (sxx syy B)
# Common integration measures cancel in the ratio; only 1/q and geometric
# factors remain. The separable cosine band lets the delta(EF) integrals be
# done analytically in one direction, leaving smooth 1-D integrals.

def RH_2D_numeric(hole_filling, ty_over_tx, a_A=13.5, b_A=3.7, c_A=20.2,
                  tx_eV=0.5, nk=4001):
    """2D tight-binding R_H (m^3/C) at T=0 for hole filling h and t_y/t_x.

    Hole filling h (charges/monomer, 0..~1.5) maps to electron filling
    fe = 1 - h/2. Analytic anchors (see selfcheck T7/T7b):
      - Q1D limit (t_y/t_x -> 0): exact R_H = (1/(nq)) k_F a/tan(k_F a);
      - isotropic low filling: exact free-electron R_H = -1/(n e) (Drude).
    """
    a, b, c = a_A * 1e-10, b_A * 1e-10, c_A * 1e-10
    tx = tx_eV * E_CHARGE
    ty = ty_over_tx * tx
    fe = 1.0 - hole_filling / 2.0
    if not (0.0 < fe < 1.0):
        raise ValueError("hole_filling outside (0, 2)")

    kx1 = np.linspace(0.0, np.pi / a, nk)

    def filling(EF):
        u = -(EF + 2.0 * tx * np.cos(kx1 * a)) / (2.0 * ty)
        frac = np.where(u <= -1.0, 1.0,
                        np.where(u >= 1.0, 0.0,
                                 np.arccos(np.clip(u, -1, 1)) / np.pi))
        return 2.0 * np.trapezoid(frac, kx1) / (2.0 * np.pi / a)

    lo, hi = -2.0 * (tx + ty), 2.0 * (tx + ty)
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if filling(mid) > fe:
            hi = mid
        else:
            lo = mid
    EF = 0.5 * (lo + hi)

    # theta integral: u = cos(ky* b) = sin(theta), removing 1/sqrt(1-u^2)
    u0 = -(EF + 2.0 * tx) / (2.0 * ty)
    upi = -(EF - 2.0 * tx) / (2.0 * ty)
    t1 = math.asin(max(min(u0, 1.0), -1.0))
    t2 = math.asin(max(min(upi, 1.0), -1.0))
    if t2 <= t1:
        raise ValueError("no kx-direction Fermi surface at this filling")
    th = np.linspace(t1, t2, nk)
    cos_kxa = np.clip(-(EF + 2.0 * ty * np.sin(th)) / (2.0 * tx), -1.0, 1.0)
    sin_kxa = np.sqrt(np.maximum(1.0 - cos_kxa ** 2, 0.0))
    X = (8.0 * tx * a / (b * HBAR ** 2)) * np.trapezoid(sin_kxa, th)
    J1 = (16.0 * tx * ty * a * b / HBAR ** 2) * \
        np.trapezoid(sin_kxa * np.sin(th), th)

    # phi integral: v = cos(kx* a) = sin(phi)
    v0 = -(EF + 2.0 * ty) / (2.0 * tx)
    vpi = -(EF - 2.0 * ty) / (2.0 * tx)
    p1 = math.asin(max(min(v0, 1.0), -1.0))
    p2 = math.asin(max(min(vpi, 1.0), -1.0))
    if p2 <= p1:
        raise ValueError("no ky-direction Fermi surface at this filling")
    ph = np.linspace(p1, p2, nk)
    cos_kyb = np.clip(-(EF + 2.0 * tx * np.sin(ph)) / (2.0 * ty), -1.0, 1.0)
    sin_kyb = np.sqrt(np.maximum(1.0 - cos_kyb ** 2, 0.0))
    Y = (8.0 * ty * b / (a * HBAR ** 2)) * np.trapezoid(sin_kyb, ph)
    J2 = (16.0 * tx * ty * a * b / HBAR ** 2) * \
        np.trapezoid(sin_kyb * np.sin(ph), ph)

    # Assembly (consistent with SM Eqs. 8-12; the spin factor 2 enters
    # sxx, syy while the sxy kernel (J1+J2) already matches SM Eq. 10,
    # hence the factor 1/4 in R_H). Overall sign and factor are pinned by
    # the two analytic anchors (selfcheck T7/T7b).
    RH_sheet = (J1 + J2) * (2.0 * np.pi) ** 2 / \
        (4.0 * (-E_CHARGE) * HBAR ** 2 * X * Y)
    return c * RH_sheet    # 2D sheet -> 3D


def n_2d_inversion(RH_target, ty_over_tx, n_ref, a_A=13.5, b_A=3.7,
                   c_A=20.2, h_grid=None):
    """Numerically invert n for general t_y/t_x (interpolate R_H(h))."""
    if h_grid is None:
        h_grid = np.linspace(0.02, 1.98, 99)
    vals = np.array([RH_2D_numeric(h, ty_over_tx, a_A, b_A, c_A)
                     for h in h_grid])
    # R_H(h) decreases monotonically to 0 on (0,1), then increases (neg.)
    if RH_target > 0:
        m = h_grid < 1.0
    else:
        m = h_grid > 1.0
    h_use, v_use = h_grid[m], vals[m]
    order = np.argsort(v_use)
    h_inv = np.interp(RH_target, v_use[order], h_use[order])
    return h_inv * n_ref


# ============================ report formatting ============================

def fmt_point(r, n_ref):
    """Human-readable multi-line report for one assessed point."""
    lines = []
    if r["label"]:
        lines.append("sample / literature entry: %s" % r["label"])
    lines.append("  measured R_H     = %+.3e m^3/C  (%+.3e cm^3/C)"
                 % (r["RH"], r["RH"] / 1e6))
    lines.append("  site density n_ref = %.3e cm^-3 (1 charge/monomer)"
                 % (n_ref / 1e6))
    lines.append("  --- conventional R_H = 1/(nq) ---")
    lines.append("  n_conv          = %.3e cm^-3  (%.2f charges/monomer)"
                 % (r["n_conv"] / 1e6, r["n_conv"] / n_ref))
    if "mu_conv" in r:
        lines.append("  mu_conv         = %.3g cm^2/Vs" % r["mu_conv"])
    lines.append("  --- Q1D model ---")
    lines.append("  x = k_F a       = %.4f rad  (half filling: pi/2=%.4f)"
                 % (r["x"], math.pi / 2))
    if r["f"] > 0:
        lines.append("  filling factor f = %.4f  (conventional overestimates "
                     "by tan(x)/x = %.2f)" % (r["f"], r["overestimation"]))
    else:
        lines.append("  filling factor f = %.4f  (R_H<0 sign-change region, "
                     "conventional formula inapplicable)" % r["f"])
    lines.append("  n_Q1D           = %.3e cm^-3  (%.3f charges/monomer)"
                 % (r["n_q1d"] / 1e6, r["filling"]))
    if "dn" in r:
        lines.append("  +/- dn          = %.2e cm^-3 (relative %.1f%%)"
                     % (r["dn"] / 1e6, r["rel_dn"] * 100))
    if "mu_q1d" in r:
        lines.append("  mu_Q1D          = %.3g cm^2/Vs" % r["mu_q1d"])
    lines.append("  --- reliability flags ---")
    for sev, msg in r["flags"]:
        lines.append("  [%s] %s" % (sev, msg))
    return "\n".join(lines)
