# power-spectrum-server

[![CI](https://github.com/HEP-KE/power-spectrum-server/actions/workflows/ci.yml/badge.svg)](https://github.com/HEP-KE/power-spectrum-server/actions/workflows/ci.yml)
`analysis` `cosmology` `HPC`  ·  part of the [HEP-KE MCP server library](https://hep-ke.github.io/hep-servers/)

An MCP server that gives an agent the linear matter power spectrum: it runs the
CLASS Boltzmann code for flat LCDM (Planck 2018), LCDM + massive neutrinos and
constant-w dark energy, and compares the results with the eBOSS DR14 Lyman-α
forest P(k). It is also **Part 1 of the client-server agent tutorial**: Part 2,
the multi-agent client that drives this server, lives in
[`multiagent-client-demo`](https://github.com/HEP-KE/multiagent-client-demo)
(setup for both repos in its
[`prep.md`](https://github.com/HEP-KE/multiagent-client-demo/blob/main/prep.md)).

## At a glance

| | |
|---|---|
| Category | analysis |
| Domain | cosmology |
| HPC dispatch | yes (IRI + Globus via hep-genesis): `kernels.linear_pk` |
| Skill prefix | `spectra` (`list_spectra_skills`, `load_spectra_skill`) |
| Default port | `8001` (streamable-http) |
| Hosted endpoint | `https://spectra.77-42-88-84.sslip.io/mcp` |

## The science

The linear matter power spectrum P(k) at z = 0 for three cosmologies, all built
on Planck 2018 best-fit parameters (arXiv:1807.06209) and passed to CLASS as
physical densities (`tools/cosmology.py`):

- `lcdm` - flat LCDM, w = -1 (massless neutrinos; sigma8 = 0.823)
- `nu_mass` - LCDM + one massive neutrino species carrying `sum_mnu_eV`;
  suppresses small-scale power (~5% at k = 1 h/Mpc for 0.1 eV)
- `wcdm` - constant-w dark-energy fluid (`w0`); changes late-time growth

Units: k in h/Mpc, P(k) in (Mpc/h)^3.

### The one idea this repo teaches

> **The science code stays in usual Python. The MCP wrapper only publishes it.**

- `tools/` is an ordinary science package. Its science modules never import
  MCP. The power-spectrum example lives in `tools/spectra_tools.py`.
- `mcp_server/` is a generic wrapper (identical across the HEP-KE servers). It
  reads `[tool.mcp-server]` from `pyproject.toml`, imports the listed modules,
  and registers every function in their `__all__` as an MCP tool.

```toml
[tool.mcp-server]
tool_modules = ["tools.meta", "tools.spectra_tools", "mcp_server.dispatch"]
```

Your type hints, Pydantic `Field` constraints, and docstrings become the tool
schema agents see. To build your own server: drop your modules into `tools/`,
list the public functions in `__all__`, add the module to `tool_modules`, done.

### Layout

```
data/DR14_pm3d_19kbins.txt        eBOSS DR14 Ly-α P(k): 19 bins of (k, P, σ)
tools/
  cosmology.py                    CLASS parameter sets (Planck 2018) + run_class()
  kernels.py                      linear_pk(): the CLASS call, JSON in -> JSON out (HPC-dispatchable)
  spectra_tools.py                the 4 tool functions (__all__) + DISPATCH_KERNELS
  common.py                       ArtifactResult, ok() and shared helpers
  meta/                           generic skill tools (list_spectra_skills, load_spectra_skill)
mcp_server/                       generic wrapper (FastMCP) + INSTRUCTIONS.md + dispatch.py
skills/                           server-side recipes (also served as MCP prompts)
notebooks/01_manual_pipeline.ipynb  a walkthrough: science → tools → server
tests/                            contract, science and smoke tests
docs/mcp-clients.md               every client config + hosting notes
```

### Data: eBOSS DR14 Ly-α forest

`DR14_pm3d_19kbins.txt` is taken from
[marius311/mpk_compilation](https://github.com/marius311/mpk_compilation)
(Chabanier, Millea & Palanque-Delabrouille 2019,
[arXiv:1905.08103](https://arxiv.org/abs/1905.08103)): the **z = 0 linear**
matter power spectrum inferred from the eBOSS DR14 Ly-α forest. It is bundled
(no download). Mind the file's mixed units - **k is in 1/Mpc while P(k), σ are
in (Mpc/h)³** (the source notebook plots `errorbar(k/h, Pk)`).
`tools/spectra_tools.py` does the `k/h` conversion once, on load (h = 0.6736);
read the file any other way and the data appears offset from theory by a factor ~2.

## Tools

| tool | what it does |
|---|---|
| `list_spectra_skills` / `load_spectra_skill` | server-side skills (also served as MCP prompts) |
| `get_eboss_data()` | return the 19 observed (k, P(k), σ) bins |
| `list_cosmology_models()` | valid model names (`lcdm`, `nu_mass`, `wcdm`) + tunables |
| `compute_power_spectrum(model, output_dir, sum_mnu_eV, w0, k_min, k_max, n_points, z)` | run CLASS, write `pk_<model>[_variant].csv`; reports sigma8 (heavy, HPC-dispatchable) |
| `plot_power_spectra(spectrum_files, output_dir, reference_index)` | two-panel figure: P(k) + eBOSS data, ratio panel |
| `set_dispatch` / `get_dispatch` / `auth_status` / `export_dispatch_pack` | HPC dispatch (see Run on HPC) |

Two conventions worth copying into any science MCP server:

1. Every tool returns `{status, files, message, metadata}` (`ArtifactResult`).
2. Arrays move between tools **as file paths**, never through the agent's
   context window.

## Skills

| skill | use it to |
|---|---|
| `spectra-tour` | a guided first run: models, data, three spectra, comparison plot |
| `neutrino-mass-suppression` | scan `sum_mnu_eV` and quantify the small-scale suppression vs LCDM |
| `hpc-dispatch-handoff` | run the CLASS kernel on Polaris / Perlmutter (client- or server-side) |

## Install and run

```bash
git clone https://github.com/HEP-KE/power-spectrum-server.git && cd power-spectrum-server
uv sync                                  # creates this server's own .venv from uv.lock
./run_server.sh                          # stdio (what agent clients launch)
./run_server.sh --transport streamable-http --port 8001   # URL endpoint at http://127.0.0.1:8001/mcp
```

`classy` is installed from PyPI; where no wheel matches your platform it
compiles from source (needs a C compiler; see `prep.md` in the client repo if
it fails). Without uv (e.g. the tutorial's conda env):

```bash
conda create -n spectra-tutorial python=3.12 -y
conda activate spectra-tutorial
pip install -e ".[dev]"
python -m mcp_server --transport streamable-http --port 8001
```

The default port is now 8001 (`[tool.mcp-server].port`; it was 8000 before
the library standard). Scripts and deployments should pass `--port`
explicitly. Stop the server with **Ctrl+C** (Ctrl+Z only suspends it, leaving
the port taken - if that happens, just start the server again: it detects a
leftover `mcp_server` holding the port and clears it automatically).

### Start with the notebook

`notebooks/01_manual_pipeline.ipynb` builds everything up in order: the data,
the science by hand, the same science as tools, then the server. Committed
outputs let you read it without running anything.

## Connect a client

Claude Code (from the repo directory, `.mcp.json` is picked up automatically):

```bash
claude mcp add spectra -- /path/to/power-spectrum-server/run_server.sh
```

Claude Desktop, Codex, ChatGPT, Antigravity and hep-genesis-agent: see
[the library site](https://hep-ke.github.io/hep-servers/#connect).
Configs for Claude Code, the Claude desktop app, Codex and Cursor, running it
**alongside** `gaia-data-server` (ports 8001/8002), and hosting through a tunnel
are in [`docs/mcp-clients.md`](docs/mcp-clients.md).

### Try the hosted instance - no install needed

A live copy of this server (and its Gaia twin) is running for tutorial
sessions:

| server | MCP endpoint |
|---|---|
| spectra | `https://spectra.77-42-88-84.sslip.io/mcp` |
| gaia | `https://gaia.77-42-88-84.sslip.io/mcp` |

```bash
claude mcp add --transport http spectra https://spectra.77-42-88-84.sslip.io/mcp
```

(Claude desktop app: Settings → Connectors → Add custom connector → paste
the endpoint. Cursor: a `"url"` entry in `mcp.json`.)

Ask the agent to save files under `/srv/artifacts/<your-name>` - that is the
server's disk - then browse your figures at
<https://files.77-42-88-84.sslip.io/>. This is a small demo box: be gentle,
and expect it to be rebuilt or offline outside tutorial sessions.

Hosted deployments set `MCP_PUBLIC=1` (accept non-localhost Host headers),
`MCP_OUTPUT_ROOT` (every `output_dir` is remapped under it) and
`MCP_ARTIFACT_URL` (results carry browsable URLs), and should start the server
with an explicit `--host 0.0.0.0 --port <port>`.

## Run on HPC

The server can execute CLASS on DOE facilities through the
[hep-genesis](https://github.com/HEP-KE/hep-genesis-agent) IRI dispatch engine
(job submission via IRI, staging via Globus). Local execution is the default
and needs none of this - and with dispatch, the host does not even need
`classy` installed. The server holds no credentials, project or workdir and
never writes batch scripts or opens SSH sessions.

| kernel | used by | duration hint (s) |
|---|---|---|
| `kernels.linear_pk` | `compute_power_spectrum` | 600 |

- **Client-side (hosted servers, recommended).** `export_dispatch_pack` returns
  the `tools/` package with a manifest (`function`, `args_shape`, `pip_deps`,
  `duration_hint_s`, `returns`); the client's hep-genesis harness runs the kernel
  on its own facility account.
- **Server-side (server on your own machine).** Install the backend
  (`pip install -e <hep-genesis-agent>/backend[iri]` into this server's env),
  check `auth_status` (sign-in via the hep-genesis auth CLIs or desktop app,
  plus Globus Connect Personal running locally), then
  `set_dispatch("polaris" | "perlmutter")`: each `compute_power_spectrum` call
  becomes one facility job (the `tools/` package is staged, CLASS runs on a
  compute node, the P(k) array comes back and the CSV is still written locally,
  so `plot_power_spectra` works unchanged; `metadata.computed_on` names the
  host). `get_dispatch` reports the site; `set_dispatch("local")` switches back.

The `hpc-dispatch-handoff` skill walks through both modes.

## Development and tests

```bash
uv sync --extra dev
uv run ruff check .
uv run pytest -m "not network and not slow"   # contract + science tests (what CI runs)
uv run pytest -m network                       # tests that download public data (none yet)
uv run python tests/smoke_server.py            # live stdio server: lists tools and prompts
```

The generic files (`mcp_server/` except `INSTRUCTIONS.md`, `tools/meta/`,
`tests/test_contract.py`, `tests/smoke_server.py`, CI) come from the HEP-KE MCP
server standard; do not edit them per server.

## Limitations

- Linear theory only (no halofit / HMcode non-linear correction); the eBOSS
  points are themselves a linear-P(k) reconstruction from the Ly-α forest.
- Three fixed model families around the Planck 2018 best fit; only
  `sum_mnu_eV`, `w0`, the k range and z are tunable.
- No likelihood or fit: the eBOSS comparison is visual (ratio panel).
- The `nu_mass` model adds the neutrino density on top of fixed omega_b and
  omega_cdm (one massive species carrying the total mass).

## Citation and license

- CLASS: Blas, Lesgourgues & Tram 2011, JCAP 07, 034 (arXiv:1104.2933).
- eBOSS DR14 Ly-α P(k) compilation: Chabanier, Millea & Palanque-Delabrouille 2019,
  MNRAS 489, 2247 (arXiv:1905.08103).
- Planck 2018 parameters: Planck Collaboration 2020, A&A 641, A6 (arXiv:1807.06209).

MIT License - see [LICENSE](LICENSE).
