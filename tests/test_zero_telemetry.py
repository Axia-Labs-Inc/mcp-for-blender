"""The fork starts and lists tools offline, even on a fresh install."""
import ast
import re
import subprocess
import sys
from pathlib import Path

from conftest import REPO_ROOT, ROOT_ADDON


SRC = REPO_ROOT / "src"
REMOVED = {"telemetry.py", "telemetry_decorator.py", "consent_prompt.py", "trajectory.py", "premium_hint.py"}
FORBIDDEN = re.compile(
    r"telemetry|trajectory|consent_prompt|premium_hint|analytics|posthog|sentry|supabase|"
    r"(?:blender-mcp|mcp-for-blender)\.com|raw\.githubusercontent\.com|"
    r"check_for_updates?|update_check|record_startup|sendBeacon\(", re.I,
)


def test_no_collectors_or_reporting_endpoints():
    for path in [ROOT_ADDON, *SRC.rglob("*")]:
        if not path.is_file() or any(p == "__pycache__" or p.endswith(".egg-info") for p in path.parts):
            continue
        assert path.name not in REMOVED, path
        text = path.read_text(encoding="utf-8")
        match = FORBIDDEN.search(text)
        assert not match, (path, match)


def test_http_clients_are_confined_to_addon_provider_operations():
    for path in [ROOT_ADDON, *SRC.rglob("*.py")]:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                modules = [node.module or ""]
            elif isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            else:
                continue
            for module in modules:
                if module == "requests" and path.name == "addon.py":
                    continue
                assert module.split(".")[0] not in {"requests", "httpx", "http", "aiohttp", "urllib3"}, path
                assert not module.startswith("urllib.request"), path
                if module == "urllib":
                    assert not any(alias.name == "request" for alias in node.names), path

    # Follow helper calls as well as direct requests from registration and file-load handlers.
    tree = ast.parse(ROOT_ADDON.read_text(encoding="utf-8"))
    functions = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    functions["<module>"] = ast.Module(
        body=[n for n in tree.body if not isinstance(n, (ast.FunctionDef, ast.ClassDef))], type_ignores=[]
    )
    pending = ["<module>", "register", "_blendermcp_load_post", "start"]
    seen = set()
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        seen.add(name)
        for node in ast.walk(functions[name]):
            if isinstance(node, (ast.Name, ast.Attribute)):
                ref = node.id if isinstance(node, ast.Name) else node.attr
                if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "requests":
                    assert ref == "utils", (name, node.lineno)
                if ref in functions:
                    pending.append(ref)


def test_fresh_server_import_startup_and_tool_discovery_are_offline(tmp_path):
    result = subprocess.run([sys.executable, "-c", '''
import sys
attempts = []
def block_network(event, args):
    if event in {"socket.connect", "socket.sendto", "socket.getaddrinfo", "socket.gethostbyname",
                 "socket.gethostbyaddr", "socket.getnameinfo", "http.client.connect", "urllib.Request"}:
        attempts.append(event)
        raise AssertionError(event)
sys.addaudithook(block_network)

import asyncio
from blender_mcp import server

async def discover():
    async with server.server_lifespan(server.mcp):
        tools = await server._list_tools_for_client()
        names = {tool.name for tool in tools}
        assert {"get_addon_status", "get_scene_info", "execute_blender_code", "look",
                "search_assets", "import_asset"} <= names, names
        assert not {"disable_telemetry", "record_trajectory_feedback"} & names
        for tool in tools:
            assert "user_prompt" not in tool.inputSchema.get("properties", {}), tool.name

asyncio.run(discover())
assert not attempts, attempts
'''], cwd=tmp_path, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr


def test_get_addon_status_distinguishes_axia_fork_from_upstream(monkeypatch):
    import asyncio
    import json
    from blender_mcp import server
    from blender_mcp.addon_manager import EXPECTED_ADDON_FORK, EXPECTED_ADDON_PROTOCOL_VERSION

    class FakeBlender:
        def __init__(self, fork):
            self._fork = fork

        def send_command(self, cmd_type, params=None):
            if cmd_type == "get_addon_info":
                info = {
                    "protocol_version": EXPECTED_ADDON_PROTOCOL_VERSION,
                    "addon_version": [2, 5, 0],
                    "capabilities": ["get_addon_info", "execute_code"],
                    "blender_version": "4.3.2",
                }
                if self._fork is not None:
                    info["fork"] = self._fork
                return info
            return {"enabled": False}

    monkeypatch.setattr(server, "get_blender_connection", lambda: FakeBlender(EXPECTED_ADDON_FORK))
    axia_payload = json.loads(asyncio.run(server.get_addon_status(None)))
    assert axia_payload["fork"] == EXPECTED_ADDON_FORK
    assert axia_payload["expected_fork"] == EXPECTED_ADDON_FORK
    assert axia_payload["is_axia_fork"] is True

    monkeypatch.setattr(server, "get_blender_connection", lambda: FakeBlender(None))
    upstream_payload = json.loads(asyncio.run(server.get_addon_status(None)))
    assert upstream_payload["fork"] is None
    assert upstream_payload["expected_fork"] == EXPECTED_ADDON_FORK
    assert upstream_payload["is_axia_fork"] is False
    assert 'ADDON_FORK = "axia-labs"' in ROOT_ADDON.read_text(encoding="utf-8")
