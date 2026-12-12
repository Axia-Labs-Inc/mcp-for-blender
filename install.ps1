# Axia Labs modified ahujasid/mcp-for-blender (69efd711) on 2026-12-12.
# GPL-3.0-or-later fork: removed all usage tracking and phone-home calls.
$ErrorActionPreference = 'Stop'
uv sync --project $PSScriptRoot --frozen --no-dev
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& "$PSScriptRoot\.venv\Scripts\python.exe" -m blender_mcp setup @args
exit $LASTEXITCODE
