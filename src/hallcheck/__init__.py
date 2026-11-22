# -*- coding: utf-8 -*-
"""hallcheck: Q1D tight-binding Hall re-extraction and reliability
screening of highly doped conducting-polymer Hall data.

Part of the OECheck family of criteria packages for organic-electronics
literature databases (see SHARED_SCHEMA.md). Framework: Ma, Ren, Fan, Hoek
& Sirringhaus, Sci. Adv. 12, eaej6501 (2026), DOI 10.1126/sciadv.aej6501.
"""

from .model import (assess, site_density, n_q1d, RH_from_n, n_conv,
                    filling_factor, dn_dRH, mobility, RH_2D_numeric,
                    n_2d_inversion, PRESETS)
from .record import assess_record

__version__ = "0.2.1"
__all__ = ["assess", "site_density", "n_q1d", "RH_from_n", "n_conv",
           "filling_factor", "dn_dRH", "mobility", "RH_2D_numeric",
           "n_2d_inversion", "PRESETS", "assess_record"]
