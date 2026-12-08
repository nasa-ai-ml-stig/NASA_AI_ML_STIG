# Lecture 36: Taming the Wild West of AI-Driven Physics (Nesar Ramachandra, 7 December 2026)

*How much of a result that AI agents produce can be traced, verified and trusted?*

## Contents

- [`Taming_Wild_West_AI_Physics_STIG.pdf`](Taming_Wild_West_AI_Physics_STIG.pdf): the 38 lecture
  slides, in three parts: foundation models and agent systems for science; the "wild west" of
  AI-led proofs and agents that work on open problems around the clock; and taming it with levels
  of control, validation, Model Context Protocol (MCP) tool servers, skills, and a record of every
  agent session.
- [`Building_Scientific_Agents_Tutorial_STIG/`](Building_Scientific_Agents_Tutorial_STIG/): local
  copy of the companion tutorial, *Building Scientific Agents*. An MCP server wraps the CLASS
  Boltzmann code as tools, and a small LangGraph multi-agent client plans the analysis, calls the
  tools and reproduces a matter power spectrum figure from a single question. Start with
  [`Building_Scientific_Agents_Tutorial_STIG/README.md`](Building_Scientific_Agents_Tutorial_STIG/README.md).

## HEP-KE: servers, agent and tutorials

The tutorial is part of HEP-KE, an open ecosystem for traceable physics research with agents:
**[hep-ke.github.io](https://hep-ke.github.io/)**. Besides the tutorial, the site offers:

- a [library of science MCP servers](https://hep-ke.github.io/hep-servers/) (CMB, Gaia, galaxy
  clusters, galaxy surveys, supernovae, weak lensing, cosmological emulators, LSST DESC, Big Bang
  nucleosynthesis, lattice QCD and more), each with its own skills, built to a shared
  [server standard](https://github.com/HEP-KE/hep-servers/blob/main/_standard/STANDARD.md). Some are
  hosted and can be used from Claude, ChatGPT, Codex or Cursor with nothing installed;
- a [starter template](https://github.com/HEP-KE/science-starter-server) (MIT License) for wrapping
  your own science code as an MCP server;
- [HEP-Genesis-Agent](https://hep-ke.github.io/hep-genesis-releases/), a desktop app and
  command-line client (alpha release, MIT License) that plans with tools from several servers, can
  send jobs to the ALCF Polaris and NERSC Perlmutter supercomputers, and leaves a report and a full
  record of each session.

These are not copied here; check the site for current versions.

## Tutorial source and credit

The tutorial was written by Nesar Ramachandra and uses two repositories; check them for updates:

- the client, **[github.com/HEP-KE/multiagent-client-demo](https://github.com/HEP-KE/multiagent-client-demo)**,
  whose slide pages are online at
  [hep-ke.github.io/multiagent-client-demo](https://hep-ke.github.io/multiagent-client-demo/);
- the server, **[github.com/HEP-KE/power-spectrum-server](https://github.com/HEP-KE/power-spectrum-server)**,
  released under the MIT License (see
  [`Building_Scientific_Agents_Tutorial_STIG/spectra-mcp-server/LICENSE`](Building_Scientific_Agents_Tutorial_STIG/spectra-mcp-server/LICENSE)).
  It was called `spectra-mcp-server` until it was renamed on 30 November 2026.

The copies are unmodified snapshots, taken on 8 December 2026 and kept here for future reference:

- `Building_Scientific_Agents_Tutorial_STIG/multiagent-client-demo/`: commit `5e859a0`
  (25 September 2026).
- `Building_Scientific_Agents_Tutorial_STIG/spectra-mcp-server/`: `power-spectrum-server` at commit
  `11501eb` (1 December 2026). The folder keeps the server's former name because the client
  notebooks look for it at `../spectra-mcp-server`.
