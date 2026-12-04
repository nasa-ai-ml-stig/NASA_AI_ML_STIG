# Research harness tutorial (Lecture 34, Boris Bolliet)

Companion notebooks for *Multi-Agent Systems and Orchestration: Building a Research Harness*.
Each notebook gives the same Pantheon+ supernova fit of the matter density to a different
organisation of agents and compares the result with an independent fit. Where these copies come
from is in the [lecture README](../README.md).

## Contents

- [`notebooks/`](notebooks/): the three notebooks, copied from Boris Bolliet's notebook
  repository.
  - [`class01/lecture01_single_agent.ipynb`](notebooks/class01/lecture01_single_agent.ipynb):
    one LangGraph agent that writes and runs Python scripts.
  - [`class01/lecture01_cmbagent_lg.ipynb`](notebooks/class01/lecture01_cmbagent_lg.ipynb):
    CMBAgent's planning and control workflow, traced with Langfuse.
  - [`class01/lecture01_opencode.ipynb`](notebooks/class01/lecture01_opencode.ipynb):
    the OpenCode coding agent with a reviewer subagent, traced with Langfuse.

  The `requirements*.txt` files next to them record the package versions of the saved runs.
- [`cmbagent/`](cmbagent/): the CMBAgent source (the `cmbagent_lg` Python package) at the exact
  commit the CMBAgent notebook's saved runs used. See [`cmbagent/README.md`](cmbagent/README.md)
  and [`cmbagent/docs/ARCHITECTURE.md`](cmbagent/docs/ARCHITECTURE.md).
- [`Pantheon_Plus_Data.tar.gz`](Pantheon_Plus_Data.tar.gz): the two Pantheon+ files the notebooks
  download (the supernova table, `Pantheon+SH0ES.dat`, and the full statistical and systematic
  covariance, `Pantheon+SH0ES_STAT+SYS.cov`), with the data release's README describing the
  columns. 10 MB compressed, 34 MB unpacked.

## Running from the local copies

The notebooks call a language model (Gemini by default, so they need a `GOOGLE_API_KEY`) and run
the code it writes, so run them in Google Colab or a container. To use the copies here instead of
downloading from GitHub, run these from this folder:

```bash
tar -xzf Pantheon_Plus_Data.tar.gz -C notebooks/class01
```

This creates `notebooks/class01/data/`. Each notebook checks that folder first and downloads the
data only if the files are missing.

For the CMBAgent notebook, also install the local CMBAgent copy and skip the notebook's first
code cell, which would otherwise install CMBAgent from GitHub:

```bash
pip install ./cmbagent
```

Python packages still come from PyPI (versions in the `requirements*.txt` files). The OpenCode
notebook installs OpenCode 1.19.5 from npm, which needs Node.js; it is not copied here because it
is a platform-specific binary. Tracing needs a Langfuse account.
