---
name: spectra-tour
description: Two-minute all-local tour of the spectra server - list the models, look at the eBOSS DR14 Ly-a data, compute CLASS P(k) for LCDM, massive neutrinos and wCDM, and plot all three against the data with a ratio panel
---

# Spectra tour (all local, < 2 min)

Goal: touch every tool once and see the headline physics: massive neutrinos
and w != -1 both lower the small-scale linear power relative to LCDM.
Use one `output_dir` for everything, e.g. `output/tour` (on the hosted server,
`/srv/artifacts/<your-name>/tour`).

## 1. Models
`list_cosmology_models()` -> three keys: `lcdm` (Planck 2018, w = -1),
`nu_mass` (tunable `sum_mnu_eV`, default 0.10 eV), `wcdm` (tunable `w0`,
default -0.9). Model names are lowercase ASCII keys.

## 2. Data
`get_eboss_data()` -> 19 bins of the z = 0 linear P(k) inferred from the
eBOSS DR14 Ly-a forest (Chabanier+2019), k = 0.31 - 3.8 h/Mpc, P in (Mpc/h)^3.
You never pass these numbers to other tools: `plot_power_spectra` draws them
itself.

## 3. Three spectra (~1 s each with CLASS)
- `compute_power_spectrum(model="lcdm", output_dir=...)` -> `pk_lcdm.csv`,
  sigma8(z=0) ~ 0.823 (massless-neutrino Planck base parameters).
- `compute_power_spectrum(model="nu_mass", sum_mnu_eV=0.1, output_dir=...)` ->
  `pk_nu_mass_mnu0.1.csv`, sigma8 ~ 0.802.
- `compute_power_spectrum(model="wcdm", w0=-0.9, output_dir=...)` ->
  `pk_wcdm_w0-0.9.csv`, sigma8 ~ 0.800.
Defaults: k = 0.001 - 4 h/Mpc, 200 log-spaced points, z = 0.

## 4. Plot
`plot_power_spectra(spectrum_files=[<lcdm csv>, <nu_mass csv>, <wcdm csv>],
output_dir=..., reference_index=0)` -> `power_spectrum_comparison.png`:
top panel P(k) with the eBOSS points, bottom panel ratios to LCDM.

## Report
The three sigma8 values, the PNG path (or its URL on the hosted server), and
one sentence: neutrinos suppress power scale-dependently (~5% at k = 1 h/Mpc
for 0.1 eV), wCDM lowers the amplitude almost uniformly; at Ly-a scales the
data are consistent with all three at the current error bars.
