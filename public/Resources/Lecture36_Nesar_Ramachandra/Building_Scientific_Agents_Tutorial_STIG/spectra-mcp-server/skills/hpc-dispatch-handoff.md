---
name: hpc-dispatch-handoff
description: Run this server's CLASS kernel (kernels.linear_pk - linear P(k) for any CLASS parameter set) on ALCF Polaris or NERSC Perlmutter through the hep-genesis IRI engine - client-side pack export (hosted) or server-side set_dispatch (own machine)
---

# HPC dispatch handoff

This server holds NO facility credentials, project, workdir or environment
settings. All facility access goes through IRI (job submission) and Globus /
the IRI filesystem API (staging) via the hep-genesis engine; nothing here
writes batch scripts or opens SSH sessions. Tool names `set_dispatch`,
`get_dispatch`, `auth_status`, `export_dispatch_pack` are a cross-server
convention matched by the hep-genesis harness.

## Kernels in this server
| kernel | when worth dispatching | duration_hint_s |
|---|---|---|
| `kernels.linear_pk` | many CLASS runs (mass / w0 / redshift scans), or a host without `classy` installed | 600 |

Args (JSON): `{"params": {CLASS parameter dict}, "k": [h/Mpc ...], "z": 0.0}`.
Build `params` exactly as the tool does: `tools/cosmology.py` (`lcdm()`,
`nu_mass(sum_mnu_eV)`, `wcdm(w0)`) plus `"P_k_max_h/Mpc": max(1.2 k_max, 1)`
and `"z_pk": z`. pip_deps: numpy, classy (classy compiles from source on the
node if no wheel matches - allow a few minutes on the first job). Returns
`k_h_per_Mpc`, `pk_Mpc_over_h_cubed`, `z`, `sigma8` - identical to the local
tool's payload. A single CLASS linear run takes ~0.3 s locally, so dispatch
only pays off for large scans or when the host lacks CLASS.

## Client-side (hosted servers - recommended)
The public instance (https://spectra.77-42-88-84.sslip.io/mcp) runs locally
on its own box; to use a facility from it:
1. `export_dispatch_pack` -> the client saves `files` locally (do NOT echo
   their contents) and reads `kernels`: each has `function`, `args_shape`,
   `pip_deps`, `duration_hint_s`, `returns`.
2. On the client's facility server call
   `run_pack_kernel(pack=<saved>/tools, function="kernels.linear_pk",
   args={...}, pip_deps=["numpy","classy"], duration>=600,
   artifact_dir=<run dir>)`.
3. Many parameter points: `wait=False` per job, then
   `find_dispatched_jobs` / `collect_dispatched_job(record=...)`. Write the
   returned arrays to CSV (`# label: ...` line, then `k_h_per_Mpc,Pk_Mpc_over_h_cubed`)
   to feed `plot_power_spectra`.

## Server-side (server runs on the user's own machine)
1. `auth_status` -> IRI + transfer tokens must be "available".
2. `set_dispatch("perlmutter" | "polaris")`. Each `compute_power_spectrum`
   call is now one facility job; the CSV is still written locally (so
   `plot_power_spectra` is unchanged) and `metadata.computed_on` reports the
   facility host. Light tools stay local. `set_dispatch("local")` to undo.
3. Never blind-retry a failed dispatch: surface the error. A walltime
   rejection may be resubmitted ONCE with a shorter duration.
