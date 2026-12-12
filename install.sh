#!/bin/sh
# Axia Labs modified ahujasid/mcp-for-blender (69efd711) on 2026-12-12.
# GPL-3.0-or-later fork: removed all usage tracking and phone-home calls.
set -eu
cd "$(dirname "$0")"
uv sync --frozen --no-dev
exec .venv/bin/python -m blender_mcp setup "$@"
