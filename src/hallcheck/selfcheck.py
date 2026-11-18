# -*- coding: utf-8 -*-
"""Built-in self-checks (`hallcheck check`): reproduce paper values and
numeric anchors. Mirrors the `q1d_hall.py check` battery; refactored to
return results programmatically (like fetcheck.selfcheck).
"""

from __future__ import annotations

import math

from .model import (E_CHARGE, C_const, x_from_RH, n_q1d, RH_from_n,
                    n_conv, filling_factor, dn_dRH, site_density,
                    RH_2D_numeric, n_2d_inversion)

PBTTT_ABC = (13.5, 3.7, 20.2)   # Angstrom


def run_checks():
    """Run all self-checks; return list of dicts(name, passed, detail).

    T1-T6, T9, T10: analytic anchors and paper values (Sci. Adv. 2026).
    T7/T7b/T8: 2D numeric model consistency (paper Suppl. Disc. 3).
    """
    n_ref = site_density(*PBTTT_ABC)
    results = []

    def expect(name, cond, detail=""):
        results.append(dict(name=name, passed=bool(cond), detail=detail))

    # T1: site density - paper value 9.91e20 cm^-3
    expect("T1 n_ref(PBTTT)=9.91e20 cm^-3",
           abs(n_ref / 1e6 - 9.91e20) / 9.91e20 < 0.005,
           "(got %.3e)" % (n_ref / 1e6))

    # T2: low-filling limit R_H = (1/nq) f with f -> 1
    n_low = 0.05 * n_ref
    RH_low = RH_from_n(n_low, n_ref)
    x_low = math.pi * 0.05 / 2
    RH_lim = filling_factor(x_low) / (n_low * E_CHARGE)
    expect("T2 low-filling limit f->1",
           abs(RH_low - RH_lim) / RH_lim < 1e-9
           and abs(RH_low - 1 / (n_low * E_CHARGE)) / (1 / (n_low * E_CHARGE)) < 5e-3,
           "(RH=%.4e, 1/nq=%.4e, f=%.5f)" % (RH_low, 1 / (n_low * E_CHARGE),
                                             filling_factor(x_low)))

    # T3: forward/inverse round trip
    n_test = 0.73 * n_ref
    expect("T3 forward/inverse round trip",
           abs(n_q1d(RH_from_n(n_test, n_ref), n_ref) - n_test) / n_test < 1e-12)

    # T4: sign change at half filling
    expect("T4 sign change at half filling",
           RH_from_n(0.999 * n_ref, n_ref) > 0 > RH_from_n(1.001 * n_ref, n_ref))

    # T5: paper data point - M1 perp at VG=-1.5 V: RH = 5.32e-9 m^3/C
    n_ex = n_q1d(5.32e-9, n_ref)
    expect("T5 paper point RH=5.32e-9 -> n≈6.8e20 cm^-3",
           6.4e26 < n_ex < 7.2e26, "(got %.3e)" % (n_ex / 1e6))

    # T6: saturation - small RH should give ~9.64e20 (paper M1 perp)
    n_sat = n_q1d(4.3e-10, n_ref)
    expect("T6 RH=4.3e-10 -> n≈9.64e20 (saturates at 1 charge/monomer)",
           abs(n_sat / 1e6 - 9.64e20) / 9.64e20 < 0.01,
           "(got %.3e)" % (n_sat / 1e6))

    # T7: 2D numeric model at strong anisotropy (ty/tx=1:100) -> Q1D
    for hh in (0.5, 0.8):
        RH_num = RH_2D_numeric(hh, 1e-2)
        RH_ana = RH_from_n(hh * n_ref, n_ref)
        dev = abs(RH_num - RH_ana) / abs(RH_ana)
        expect("T7 2D(ty/tx=1e-2)~Q1D @h=%.1f" % hh, dev < 0.03,
               "(num=%.4e, ana=%.4e, dev %.2f%%)" % (RH_num, RH_ana, dev * 100))

    # T7b: isotropic low electron filling -> free electron R_H = -1/(ne)
    fe_low = 0.01
    RH_fe = RH_2D_numeric(2 * (1 - fe_low), 1.0)
    RH_free = -1.0 / (2 * fe_low * n_ref * E_CHARGE)
    expect("T7b isotropic low filling = free electron (Drude)",
           abs(RH_fe - RH_free) / abs(RH_free) < 0.05,
           "(num=%.4e, free=%.4e)" % (RH_fe, RH_free))

    # T8: paper Suppl. Disc. 3 - isotropic 2D inversion deviates < 20%
    RH_t = RH_from_n(0.8 * n_ref, n_ref)
    n_iso = n_2d_inversion(RH_t, 1.0, n_ref)
    dev8 = abs(n_iso - 0.8 * n_ref) / (0.8 * n_ref)
    expect("T8 isotropic 2D inversion dev < 20% (paper conclusion)",
           dev8 < 0.20, "(dev %.1f%%)" % (dev8 * 100))

    # T9: uncertainty formula vs numeric derivative
    RH0, d = 3e-9, 1e-13
    ana = dn_dRH(RH0, n_ref)
    num = abs(n_q1d(RH0 + d, n_ref) - n_q1d(RH0 - d, n_ref)) / (2 * d)
    expect("T9 dn/dRH analytic formula", abs(ana - num) / num < 1e-3)

    # T10: overestimation identity n_conv/n_Q1D = tan(x)/x
    RH0 = 5.32e-9
    x0 = x_from_RH(RH0, n_ref)
    expect("T10 n_conv/n_Q1D = tan(x)/x",
           abs(n_conv(RH0) / n_q1d(RH0, n_ref) - math.tan(x0) / x0)
           / (math.tan(x0) / x0) < 1e-10)

    return results
