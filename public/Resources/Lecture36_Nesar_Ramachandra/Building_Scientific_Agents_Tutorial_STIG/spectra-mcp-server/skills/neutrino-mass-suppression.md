---
name: neutrino-mass-suppression
description: Quantify how the total neutrino mass suppresses the linear matter power spectrum - scan sum_mnu_eV with compute_power_spectrum, read the ratio to LCDM at fixed k, and compare with the Delta P/P ~ -8 f_nu rule and the eBOSS Ly-a errors
---

# Neutrino-mass suppression of P(k)

Massive neutrinos free-stream below their free-streaming scale, so P(k)
is suppressed on small scales; at k >> k_fs the linear-theory rule of thumb
is Delta P / P ~ -8 f_nu with f_nu = Omega_nu / Omega_m and
Omega_nu h^2 = sum_mnu / 93.14 eV. This server's `nu_mass` model keeps
omega_b and omega_cdm fixed and ADDS the neutrino density (CLASS N_ncdm = 1,
one massive species carrying the total mass, N_ur = 2.0308), so the large-scale
amplitude also shifts slightly - quote ratios, not absolute P.

## Steps
1. Baseline: `compute_power_spectrum(model="lcdm", output_dir=D, k_min=0.001,
   k_max=4.0, n_points=200)`.
2. Scan masses (one call each; the CSV name carries the mass, so nothing is
   overwritten): `compute_power_spectrum(model="nu_mass", sum_mnu_eV=m,
   output_dir=D)` for m in 0.06, 0.12, 0.3, 0.6 (tool range 0 - 1 eV).
   Note each call's `metadata.sigma8`.
3. Plot: `plot_power_spectra(spectrum_files=[lcdm, m=0.06, 0.12, 0.3, 0.6],
   output_dir=D, reference_index=0)` (max 6 files per plot). The ratio panel
   shows the suppression step; the eBOSS points show where Ly-a data sit.
4. Numbers: read two CSVs (columns `k_h_per_Mpc`, `Pk_Mpc_over_h_cubed`, after
   a `# label:` line) and take P_nu / P_lcdm at k = 1 h/Mpc. Expected at z = 0:
   0.970 (0.06 eV), 0.947 (0.1 eV), 0.835 (0.3 eV), 0.689 (0.6 eV). Compare with -8 f_nu
   (f_nu ~ 0.0075 per 0.1 eV for omega_m ~ 0.143).
5. Optional redshift check: repeat one mass with z=2 (Ly-a forest redshift);
   the suppression is slightly weaker at higher z (0.1 eV, k = 1 h/Mpc: ratio
   0.947 at z = 0 vs 0.952 at z = 2) because neutrinos have had less time to
   slow the growth.

## Report
A small table (sum_mnu, sigma8, P_nu/P_lcdm at k = 0.1 and 1 h/Mpc), the PNG
path, and whether the eBOSS error bars (~10-20% per bin) can distinguish
0.06 eV from 0.3 eV by eye (they cannot alone; that needs the full Ly-a
likelihood with nuisance marginalisation, which this server does not do).

Heavy scans: each `compute_power_spectrum` is a dispatchable kernel - see
the `hpc-dispatch-handoff` skill to run many masses on Polaris/Perlmutter.
