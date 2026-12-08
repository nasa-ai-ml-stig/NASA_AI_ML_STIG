"""HEP-KE MCP server contract (generic - copied verbatim into every server).

Every server in the library passes these tests. Sections switch on what the
server declares in pyproject.toml [tool.mcp-server]:

- core      every server: config keys, tool modules, docstrings, skills
- hpc       hpc = true: IRI dispatch tools + a well-formed dispatch pack
- data      tools/registry.py present: dataset registry + data-kind tagging

Spec: _standard/STANDARD.md in the MCPs_servers library.
"""

import importlib
import inspect
import json
from pathlib import Path

import pytest

from mcp_server.server import configured_tool_module_names, create_server, server_config
from tools.common import ArtifactResult
from tools.meta import PREFIX
from tools.meta.skills import parse_frontmatter, skill_files, skill_index

REPO = Path(__file__).resolve().parents[1]
CFG = server_config()
HPC = bool(CFG.get("hpc", False))
HAS_REGISTRY = (REPO / "tools" / "registry.py").is_file()

CATEGORY_TAGS = {"data", "analysis", "trial", "tutorial"}
DOMAIN_TAGS = {"cosmology", "particle-physics", "nuclear-physics"}
DISPATCH_TOOLS = {"set_dispatch", "get_dispatch", "auth_status", "export_dispatch_pack"}


def _exposed():
    """{tool name: function} over every configured tool module."""
    out = {}
    for name in configured_tool_module_names():
        mod = importlib.import_module(name)
        for fn in mod.__all__:
            out[fn] = getattr(mod, fn)
    return out


# ------------------------------------------------------------------ core
def test_config_keys():
    for key in ("name", "skill_prefix", "port", "hpc", "tags", "instructions_file", "tool_modules"):
        assert key in CFG, f"[tool.mcp-server] is missing {key!r}"
    assert isinstance(CFG["port"], int) and 1024 < CFG["port"] < 65536
    assert isinstance(CFG["hpc"], bool)
    assert CFG["skill_prefix"].isidentifier(), "skill_prefix must be a python identifier (used in tool names)"
    assert (REPO / CFG["instructions_file"]).is_file(), "instructions_file must exist"
    assert (REPO / CFG["instructions_file"]).read_text(encoding="utf-8").strip()


def test_tags_use_the_shared_vocabulary():
    tags = set(CFG["tags"])
    assert tags <= CATEGORY_TAGS | DOMAIN_TAGS, f"unknown tags {tags - CATEGORY_TAGS - DOMAIN_TAGS}"
    assert tags & CATEGORY_TAGS, f"need one category tag from {sorted(CATEGORY_TAGS)}"
    assert "hpc" not in tags, "HPC is declared by hpc = true, not a tag"


def test_tool_modules_order():
    mods = configured_tool_module_names()
    assert mods[0] == "tools.meta", "tools.meta comes first"
    assert ("mcp_server.dispatch" in mods) == HPC, "mcp_server.dispatch is listed iff hpc = true"
    if HPC:
        assert mods[-1] == "mcp_server.dispatch", "mcp_server.dispatch is listed last"


def test_tool_modules_import_and_define_all():
    for name in configured_tool_module_names():
        mod = importlib.import_module(name)
        assert hasattr(mod, "__all__"), name
        for fn in mod.__all__:
            assert callable(getattr(mod, fn)), (name, fn)


def test_tool_names_unique_and_documented():
    seen = {}
    for name in configured_tool_module_names():
        for fn in importlib.import_module(name).__all__:
            assert fn not in seen, f"tool {fn!r} exported by both {seen[fn]} and {name}"
            seen[fn] = name
    for fn_name, fn in _exposed().items():
        doc = inspect.cleandoc(fn.__doc__ or "")
        assert len(doc) >= 20, f"tool {fn_name!r} needs a docstring that says when to use it"


def test_server_builds_and_registers_everything():
    import anyio

    mcp = create_server()
    tools = {t.name for t in anyio.run(mcp.list_tools)}
    assert set(_exposed()) == tools
    prompts = {p.name for p in anyio.run(mcp.list_prompts)}
    assert set(skill_index()) <= prompts, "every skill is also served as an MCP prompt"


def test_skills_present_and_well_formed():
    files = skill_files()
    assert len(files) >= 2, "each server ships a tour skill plus at least one science recipe"
    for path in files:
        meta = parse_frontmatter(path)
        assert meta.get("name") == path.stem, f"{path.name}: frontmatter name must equal the file stem"
        assert len(meta.get("description", "")) >= 20, f"{path.name}: needs a one-line description"
    assert f"{PREFIX.replace('_', '-')}-tour" in skill_index(), f"missing skills/{PREFIX.replace('_', '-')}-tour.md"


def test_skill_tools_round_trip():
    meta = importlib.import_module("tools.meta")
    listed = getattr(meta, f"list_{PREFIX}_skills")()
    assert isinstance(listed, ArtifactResult) and listed.metadata["skills"]
    first = next(iter(listed.metadata["skills"]))
    loaded = getattr(meta, f"load_{PREFIX}_skill")(first)
    assert loaded.metadata["instructions"].startswith("---")


# ------------------------------------------------------------------ hpc
hpc_only = pytest.mark.skipif(not HPC, reason="hpc = false")


@hpc_only
def test_dispatch_tools_registered():
    assert DISPATCH_TOOLS <= set(_exposed())
    assert "hpc-dispatch-handoff" in skill_index()
    text = getattr(importlib.import_module("tools.meta"), f"load_{PREFIX}_skill")("hpc-dispatch-handoff")
    assert "IRI" in text.metadata["instructions"]


@hpc_only
def test_dispatch_pack_shape_and_safety():
    from mcp_server.dispatch import _PACK_MAX_BYTES, _PACK_MAX_FILES, export_dispatch_pack

    pack = export_dispatch_pack()["dispatch_pack"]
    assert pack["name"] == "tools"
    assert 0 < pack["file_count"] <= _PACK_MAX_FILES
    assert 0 < pack["bytes"] <= _PACK_MAX_BYTES
    json.dumps(pack)
    for rel in pack["files"]:
        assert rel.startswith("tools/") and ".." not in rel and "__pycache__" not in rel
    assert pack["kernels"], "an hpc server declares at least one DISPATCH_KERNELS entry"
    for key, k in pack["kernels"].items():
        assert {"function", "pip_deps", "duration_hint_s"} <= set(k), key


@hpc_only
def test_dispatch_kernels_resolve():
    from mcp_server.dispatch import export_dispatch_pack

    for key, k in export_dispatch_pack()["dispatch_pack"]["kernels"].items():
        module, _, fn = k["function"].rpartition(".")
        mod = importlib.import_module(module if module.startswith("tools.") else f"tools.{module}")
        assert callable(getattr(mod, fn)), f"kernel {key}: {k['function']} is not importable"


_NODE_IMPORT = """
import importlib, json, sys, types
sys.modules["matplotlib"] = None   # never installed in a kernel environment
sys.modules["mcp"] = None
stub = types.ModuleType("tools")    # the engine replaces tools/__init__.py with an empty stub
stub.__path__ = [sys.argv[1]]
sys.modules["tools"] = stub
for module in json.loads(sys.argv[2]):
    importlib.import_module(module)
"""


@hpc_only
def test_kernels_import_like_on_a_compute_node():
    import subprocess
    import sys

    from mcp_server.dispatch import export_dispatch_pack

    modules = sorted({"tools." + k["function"].rpartition(".")[0].removeprefix("tools.")
                      for k in export_dispatch_pack()["dispatch_pack"]["kernels"].values()
                      if not (k.get("env_kernel") or k.get("env_setup_required"))})  # env kernels: own stack
    r = subprocess.run([sys.executable, "-c", _NODE_IMPORT, str(REPO / "tools"), json.dumps(modules)],
                       capture_output=True, text=True, cwd=REPO)
    assert r.returncode == 0, ("a kernel module (or its family __init__) imports matplotlib/mcp at module "
                               f"scope, which the compute node does not have:\n{r.stderr[-1500:]}")


@hpc_only
def test_dispatch_defaults_to_local():
    from mcp_server.dispatch import get_dispatch, remote_site

    assert remote_site() is None
    assert "local" in get_dispatch().lower()


# ------------------------------------------------------------------ data
data_only = pytest.mark.skipif(not HAS_REGISTRY, reason="no tools/registry.py (not a data server)")


def _science_kinds():
    out = {}
    for name in configured_tool_module_names():
        if name == "mcp_server.dispatch":
            continue
        mod = importlib.import_module(name)
        for fn in mod.__all__:
            out[f"{name}.{fn}"] = getattr(getattr(mod, fn), "data_kind", None)
    return out


@data_only
def test_dataset_meta_tools():
    meta = importlib.import_module("tools.meta")
    r = getattr(meta, f"list_{PREFIX}_datasets")()
    assert isinstance(r, ArtifactResult) and r.metadata["datasets"]


@data_only
def test_every_tool_declares_its_data_kind():
    for tool, kind in _science_kinds().items():
        assert kind in ("catalog", "summary_statistic", "published_result", "meta"), \
            f"{tool} has no @data_kind(...) (got {kind!r})"


@data_only
def test_registry_offers_catalogs_and_summary_statistics():
    from tools.registry import DATASETS

    n = {"catalog": 0, "summary_statistic": 0}
    for key, d in DATASETS.items():
        products = d.get("products")
        assert isinstance(products, dict), f"{key}: products must be a dict keyed by data kind"
        assert set(products) <= {"catalog", "summary_statistic", "published_result"}, key
        for k in n:
            n[k] += bool(products.get(k))
    assert n["catalog"] >= 1, "server must expose at least one catalog-level dataset"
    assert n["summary_statistic"] >= 1, "server must expose at least one summary-statistic dataset"


@data_only
def test_catalog_and_summary_statistic_tools_exist():
    kinds = set(_science_kinds().values())
    assert {"catalog", "summary_statistic"} <= kinds, f"need catalog and summary-statistic tools, have {kinds}"


def test_published_results_are_stamped_comparison_only():
    from tools.common import data_kind, ok

    @data_kind("published_result")
    def published():
        return ok("x")

    r = published()
    assert r.metadata["data_kind"] == "published_result" and "comparison only" in r.metadata["comparison_only"]
