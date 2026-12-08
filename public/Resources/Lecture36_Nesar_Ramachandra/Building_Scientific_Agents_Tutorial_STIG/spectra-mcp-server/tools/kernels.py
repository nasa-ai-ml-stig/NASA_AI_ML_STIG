"""Dispatchable power-spectrum kernels (JSON in -> JSON out).

Imports ONLY numpy (+ classy, the declared pip_dep, lazily inside the
function), so this file runs unchanged on a facility node via
mcp_server.dispatch.run_kernel / the client-side export_dispatch_pack.
It deliberately has no package-relative imports: the dispatch engine stages
tools/ and imports ``kernels`` as a top-level module.
"""

from __future__ import annotations

import numpy as np


def linear_pk(params: dict, k: list, z: float = 0.0) -> dict:
    """Linear matter power spectrum P(k) with the CLASS Boltzmann code.

    Args:
        params: CLASS parameter dictionary (physical densities, see
            tools/cosmology.py builders). ``output`` must include ``mPk``.
        k: wavenumbers in h/Mpc.
        z: redshift (params["z_pk"] is raised to z if lower).

    Returns:
        {"k_h_per_Mpc": [...], "pk_Mpc_over_h_cubed": [...], "z": z,
         "sigma8": float} - P(k) in (Mpc/h)^3, same length as k; sigma8 at z=0.
    """
    from classy import Class

    params = dict(params)
    params.setdefault("output", "mPk")
    params["z_pk"] = max(float(params.get("z_pk", 0.0)), float(z))
    h = float(params["h"])
    k_arr = np.asarray(k, dtype=float)
    cosmo = Class()
    cosmo.set(params)
    cosmo.compute()
    try:
        # classy wants k in 1/Mpc and returns P(k) in Mpc^3; convert to h units.
        pk = np.array([cosmo.pk(ki * h, z) * h**3 for ki in k_arr])
        sigma8 = float(cosmo.sigma8())
    finally:
        cosmo.struct_cleanup()
        cosmo.empty()
    return {"k_h_per_Mpc": k_arr.tolist(), "pk_Mpc_over_h_cubed": pk.tolist(), "z": float(z), "sigma8": sigma8}
