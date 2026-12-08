# Building Scientific Agents tutorial (Lecture 36, Nesar Ramachandra)

Companion tutorial for *Taming the Wild West of AI-Driven Physics*. Part 1 is a Model Context
Protocol (MCP) server that publishes cosmology code as tools; Part 2 is a small LangGraph
multi-agent client that connects to it, plans, calls the tools and, from a single question,
reproduces a figure comparing matter power spectra with eBOSS data. Where these copies come from
is in the [lecture README](../README.md).

## Contents

- [`spectra-mcp-server/`](spectra-mcp-server/) (Part 1): the server. The science code in `tools/`
  is ordinary Python: `tools/spectra_tools.py` computes the linear matter power spectrum P(k) with
  the CLASS Boltzmann code for ΛCDM, ΛCDM with massive neutrinos, and constant-w dark energy, and
  plots it against the eBOSS DR14 Lyman-α forest data. The generic wrapper in `mcp_server/`
  publishes those functions as MCP tools, and `skills/` holds recipes for using them.
  [`notebooks/01_manual_pipeline.ipynb`](spectra-mcp-server/notebooks/01_manual_pipeline.ipynb)
  builds it up step by step. See [`spectra-mcp-server/README.md`](spectra-mcp-server/README.md).
- [`multiagent-client-demo/`](multiagent-client-demo/) (Part 2): the client, about 300 lines of
  Python in `agents/` with two roles: a lead that plans and writes the report, and a worker that
  carries out one step of the plan at a time. See
  [`multiagent-client-demo/README.md`](multiagent-client-demo/README.md).
  - [`prep.md`](multiagent-client-demo/prep.md): setup for both parts (about 10 minutes).
  - [`notebooks/02_demo_client.ipynb`](multiagent-client-demo/notebooks/02_demo_client.ipynb): the
    tutorial itself.
  - [`notebooks/03_next_steps.ipynb`](multiagent-client-demo/notebooks/03_next_steps.ipynb): the
    stdio transport, skills, memory, follow-up queries, and an open-weight model through Groq.
  - [`notebooks/04_gaia_demo.ipynb`](multiagent-client-demo/notebooks/04_gaia_demo.ipynb) and
    [`notebooks/05_multi_server.ipynb`](multiagent-client-demo/notebooks/05_multi_server.ipynb):
    the same client pointed at a Gaia server, and at both servers at once. They need the Gaia
    server, [github.com/HEP-KE/gaia-data-server](https://github.com/HEP-KE/gaia-data-server), which
    is not copied here.
  - [`link_servers.md`](multiagent-client-demo/link_servers.md): how to try the hosted servers from
    Claude, ChatGPT, Claude Code, Codex or Cursor with nothing installed, with example questions.
  - [`docs/`](multiagent-client-demo/docs/): the tutorial's slide pages, also online at
    [hep-ke.github.io/multiagent-client-demo](https://hep-ke.github.io/multiagent-client-demo/).
    [`walkthrough.pdf`](multiagent-client-demo/walkthrough.pdf) has 18 slides introducing the
    tutorial.

## Running from the local copies

The two folders sit side by side, as `prep.md` expects. Follow `prep.md` from step 2, using these
folders instead of cloning. The notebooks call a language model, Gemini by default
(`GOOGLE_API_KEY`) or Groq (`GROQ_API_KEY`); put the keys in `multiagent-client-demo/.env`, starting
from `.env.example`.

The server copy is newer than the client: on 30 November 2026 it was moved to the HEP-KE server
standard. It keeps the tools the client's notebooks and skill call (`list_cosmology_models`,
`compute_power_spectrum`, `plot_power_spectra`), but two details changed:

- Ports. The server now defaults to port 8001, `prep.md` and the text of notebook 02 start it on
  port 8000, and notebook 02's connection cell connects to `http://127.0.0.1:8004/mcp`. Start the
  server on the port the cell uses, or change the URL in the cell:

  ```bash
  cd spectra-mcp-server
  python -m mcp_server --transport streamable-http --port 8004
  ```

  Notebooks 03 and 05 start the server themselves over stdio and need no port.
- Tests. `pytest` in `spectra-mcp-server/` now runs more tests than the 7 that `prep.md` expects.
