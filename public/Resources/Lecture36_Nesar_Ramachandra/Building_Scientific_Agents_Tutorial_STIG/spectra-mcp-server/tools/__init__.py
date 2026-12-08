"""Science tool package.

MCP tools are the names in each tool module's ``__all__``; the modules served
are listed in pyproject.toml [tool.mcp-server].tool_modules:

- tools.meta           generic skill discovery (list_spectra_skills, load_spectra_skill)
- tools.spectra_tools  the power-spectrum tools (CLASS vs eBOSS DR14 Ly-a)

cosmology.py holds the CLASS parameter sets, kernels.py the dispatchable CLASS
kernel (HPC). The re-exports below keep ``from tools import ...`` working for
the notebook and plain-Python use.
"""

from .spectra_tools import (
    ArtifactResult,
    compute_power_spectrum,
    get_eboss_data,
    list_cosmology_models,
    plot_power_spectra,
)

__all__ = [
    "ArtifactResult",
    "get_eboss_data",
    "list_cosmology_models",
    "compute_power_spectrum",
    "plot_power_spectra",
]
