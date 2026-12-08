"""Science checks: the CLASS kernel against known numbers, and the local/HPC code path."""

import json

import numpy as np
import pytest

from tools import compute_power_spectrum, kernels
from tools.cosmology import lcdm, nu_mass, run_class, wcdm
from tools.spectra_tools import DISPATCH_KERNELS

K = [0.01, 0.1, 1.0]


@pytest.fixture(scope="module")
def pk_lcdm():
    return kernels.linear_pk(lcdm(), K, 0.0)


def test_kernel_is_json_safe_and_matches_planck_sigma8(pk_lcdm):
    json.dumps(pk_lcdm)
    assert pk_lcdm["k_h_per_Mpc"] == K
    # Planck 2018 base parameters with massless neutrinos: sigma8 ~ 0.82
    assert 0.80 < pk_lcdm["sigma8"] < 0.84
    # P(k=0.1 h/Mpc) ~ 5.6e3 (Mpc/h)^3 for Planck LCDM at z=0
    assert 5.0e3 < pk_lcdm["pk_Mpc_over_h_cubed"][1] < 6.2e3


def test_massive_neutrinos_suppress_small_scale_power(pk_lcdm):
    nu = kernels.linear_pk(nu_mass(0.10), K, 0.0)
    ratio = np.array(nu["pk_Mpc_over_h_cubed"]) / np.array(pk_lcdm["pk_Mpc_over_h_cubed"])
    # suppression grows with k; ~ 5% at k = 1 h/Mpc for 0.1 eV (roughly 8 f_nu at fixed omega_m h^2 basis)
    assert ratio[2] < ratio[1] < ratio[0] < 1.0
    assert 0.92 < ratio[2] < 0.97


def test_wcdm_lowers_growth(pk_lcdm):
    w = kernels.linear_pk(wcdm(-0.9), K, 0.0)
    assert w["sigma8"] < pk_lcdm["sigma8"]


def test_growth_to_z1(pk_lcdm):
    z1 = kernels.linear_pk(lcdm(), K, 1.0)
    d2 = np.array(z1["pk_Mpc_over_h_cubed"]) / np.array(pk_lcdm["pk_Mpc_over_h_cubed"])
    # scale-independent linear growth: D(z=1)/D(0) ~ 0.61 for Om ~ 0.31
    assert np.allclose(d2, d2[0], rtol=1e-3)
    assert 0.58 < np.sqrt(d2[0]) < 0.64


def test_run_class_wrapper_matches_kernel(pk_lcdm):
    pk = run_class(lcdm(), np.array(K), z=0.0)
    np.testing.assert_allclose(pk, pk_lcdm["pk_Mpc_over_h_cubed"])


def test_tool_local_path_matches_kernel(tmp_path):
    r = compute_power_spectrum(model="nu_mass", sum_mnu_eV=0.2, output_dir=str(tmp_path),
                               k_min=0.01, k_max=1.0, n_points=10)
    assert r.metadata["computed_on"] == "local"
    assert r.files[0].endswith("pk_nu_mass_mnu0.2.csv")
    k, pk = np.loadtxt(r.files[0], delimiter=",", skiprows=2).T
    p = nu_mass(0.2)
    p["P_k_max_h/Mpc"] = 1.2
    ref = kernels.linear_pk(p, k.tolist(), 0.0)
    np.testing.assert_allclose(pk, ref["pk_Mpc_over_h_cubed"], rtol=1e-6)
    assert abs(r.metadata["sigma8"] - ref["sigma8"]) < 1e-4


def test_dispatch_manifest_points_at_the_kernel():
    spec = DISPATCH_KERNELS["compute_power_spectrum"]
    assert spec["function"] == "kernels.linear_pk"
    assert "classy" in spec["pip_deps"]


def test_tool_branches_to_run_kernel_when_a_site_is_set(tmp_path, monkeypatch):
    """With a remote site active the tool must call run_kernel with JSON-safe args
    and write the same CSV from the returned payload."""
    import mcp_server.dispatch as d

    calls = {}

    def fake_run_kernel(function, args, pip_deps=None, duration=600, **kw):
        calls.update(function=function, args=args, pip_deps=pip_deps, duration=duration)
        json.dumps(args)
        return {"status": "success", "host": "fake-node", "result": kernels.linear_pk(**args)}

    monkeypatch.setitem(d._state, "site", "perlmutter")
    monkeypatch.setattr(d, "run_kernel", fake_run_kernel)
    r = compute_power_spectrum(model="lcdm", output_dir=str(tmp_path), k_min=0.01, k_max=1.0, n_points=10)
    assert calls["function"] == "kernels.linear_pk" and calls["duration"] == 600
    assert r.metadata["computed_on"] == "fake-node"
    assert len(np.loadtxt(r.files[0], delimiter=",", skiprows=2)) == 10
