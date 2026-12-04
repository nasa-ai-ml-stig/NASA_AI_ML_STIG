# Lecture 34: Multi-Agent Systems and Orchestration (Boris Bolliet, 16 November 2026)

*Building a research harness.*

## Contents

- [`Multi-Agent_Systems_and_Orchestration_STIG.pdf`](Multi-Agent_Systems_and_Orchestration_STIG.pdf):
  the 27 lecture slides.
- [`Multi-Agent_Systems_and_Orchestration_Notes_STIG.pdf`](Multi-Agent_Systems_and_Orchestration_Notes_STIG.pdf):
  17 pages of lecture notes that follow the slides in more detail: building a research harness,
  roles and control flow in LangGraph, evaluation with Langfuse, existing harnesses (CMBAgent,
  Denario, OpenCode, Skepthical, CLArXivR), and the Pantheon+ experiment, with references.
- [`Research_Harness_Tutorial_STIG/`](Research_Harness_Tutorial_STIG/): the three companion
  notebooks, with local copies of the CMBAgent source and the Pantheon+ data they use. Each
  notebook gives the same Pantheon+ supernova fit of the matter density to a different
  organisation of agents and compares the result with an independent fit. Start with
  [`Research_Harness_Tutorial_STIG/README.md`](Research_Harness_Tutorial_STIG/README.md).

In Boris Bolliet's own course, *Multi-Agent Systems for Science*, this session is Lecture 0, and
the notebook titles use that numbering.

## Source and credit

The slides, notes and notebooks are by Boris Bolliet (University of Cambridge). The original
materials are on the course page,
**[teaching.borisbolliet.io/mas-2026/lectures/class01](https://teaching.borisbolliet.io/mas-2026/lectures/class01/)**,
and the notebooks are in
**[github.com/borisbolliet/mas-science-2026-notebooks](https://github.com/borisbolliet/mas-science-2026-notebooks)**,
where each opens in Google Colab; check there for updates.

- The slides and notes are the PDFs from the course page, renamed to this repository's convention.
- `Research_Harness_Tutorial_STIG/notebooks/` is an unmodified snapshot of the notebook repository
  at commit `cd3d175` (16 November 2026), taken on 19 November 2026.
- `Research_Harness_Tutorial_STIG/cmbagent/` is an unmodified snapshot of
  **[github.com/CMBAgents/cmbagent](https://github.com/CMBAgents/cmbagent)** (MIT License, see
  [`Research_Harness_Tutorial_STIG/cmbagent/LICENSE`](Research_Harness_Tutorial_STIG/cmbagent/LICENSE))
  at commit `56a4aea` (16 November 2026), the commit pinned in `requirements_lg.txt`, taken on
  19 November 2026.
- The Pantheon+ files are unmodified copies from the Pantheon+ data release,
  **[github.com/PantheonPlusSH0ES/DataRelease](https://github.com/PantheonPlusSH0ES/DataRelease)**
  (commit `c447f0f`, folder `Pantheon+_Data/4_DISTANCES_AND_COVAR/`), taken on 19 November 2026.
  If you use them, cite Scolnic et al. 2022 (ApJ 938, 113) and Brout et al. 2022 (ApJ 938, 110).
  With them, the notebooks' reference fit gives Ωm = 0.3316 ± 0.0182 from 1590 light curves,
  matching the lecture notes.

These copies are kept here so the lecture still works if the originals move or change.
