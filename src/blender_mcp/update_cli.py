# Axia Labs modified ahujasid/mcp-for-blender (69efd711) on 2026-12-12.
# GPL-3.0-or-later fork: removed all usage tracking and phone-home calls.
"""Update installed addons from this local distribution only."""

from .addon_manager import addon_version_label, update_installed_addons
from .setup_cli import OUTDATED, PACKAGE, blender_is_running, client_state, detect_clients


def _update_addon(dry_run: bool) -> tuple[bool, bool]:
    """Print what happened to each installed addon. Returns (any updated, any failed)."""
    print("Blender addon:")
    try:
        results = update_installed_addons(dry_run=dry_run)
    except FileNotFoundError as e:
        print(f"  {e}")
        return False, True
    if not results:
        print(f"  Not installed. Run `{PACKAGE} setup` to install and enable it.")
        return False, False

    verb = "would update" if dry_run else "updated"
    for r in results:
        if r.action == "updated":
            print(f"  ✓ {verb} {r.path} (was {addon_version_label(r.installed)})")
        elif r.action == "current":
            print(f"  {r.path}: already up to date")
        elif r.action == "newer":
            print(f"  {r.path}: {addon_version_label(r.installed)} is newer than this release, left alone")
        else:
            print(f"  ✗ {r.path}: {r.detail}")
    updated = any(r.action == "updated" for r in results)
    if updated and not dry_run:
        print("  (the previous file is kept beside each one as .bak)")
    return updated, any(r.action == "failed" for r in results)


def _old_package_clients() -> list[str]:
    """Clients still configured to run the pre-rename blender-mcp package."""
    names: list[str] = []
    for client in detect_clients():
        try:
            if client_state(client).status == OUTDATED:
                names.append(client.name)
        except Exception:
            continue
    return names


def run_update(dry_run: bool = False) -> int:
    addon_updated, addon_failed = _update_addon(dry_run)
    print()

    old_clients = _old_package_clients()
    if old_clients:
        print(f"Still running the old blender-mcp package: {', '.join(old_clients)}.")
        print(f"  Run `{PACKAGE} setup` to switch them over.")
        print()

    if dry_run:
        return 0

    print("Next:")
    if addon_updated:
        if blender_is_running():
            print("  • Blender is open: restart it, or Preferences → Add-ons → disable and re-enable")
            print("    'Interface: MCP for Blender', to load the new addon.")
        else:
            print("  • Open Blender. The new addon loads on launch.")
    if not addon_updated:
        print("  • Nothing to do: everything is up to date.")
    return 1 if addon_failed else 0
