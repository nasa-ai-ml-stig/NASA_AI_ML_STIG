#!/bin/bash
# stdio launcher for agent configs (Claude Code/Desktop, Codex, hep-genesis ...).
# Runs from the repo root with this server's own environment:
#   $MCP_PYTHON if set, else .mcp-env/bin/python (servers with a conda/micromamba
#   stack, e.g. desc), else .venv/bin/python (created by `uv sync`).
cd "$(dirname "$0")"
PY="${MCP_PYTHON:-}"
if [ -z "$PY" ]; then
  for candidate in .mcp-env/bin/python .venv/bin/python; do
    if [ -x "$candidate" ]; then PY="$candidate"; break; fi
  done
fi
if [ -z "$PY" ]; then
  echo "No environment here - run: uv sync" >&2
  exit 1
fi
exec "$PY" -m mcp_server "$@"
