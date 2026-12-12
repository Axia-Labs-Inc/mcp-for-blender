# MCP for Blender

A community-built, open-source project. Not affiliated with or endorsed by the Blender Foundation.

MCP for Blender connects Claude to the Blender running on your computer. Claude can read your scene, write and run Blender Python to create and edit objects, materials, lighting and animation, and look at the result from any angle to check its own work. It can also pull free models, textures and HDRIs from Poly Haven, Sketchfab and Poly Pizza, and generate new 3D models or Gaussian-splat worlds with services you choose to switch on.

This plugin runs [Axia Labs' zero-telemetry fork](https://github.com/Axia-Labs-Inc/mcp-for-blender) locally. Axia Labs modified ahujasid/mcp-for-blender at `69efd711` on 2026-12-12 to remove all telemetry and phone-home calls.

## Where it works

- **Claude Code**: terminal, IDE extensions and the desktop app's Code tab
- **Cowork**, when the session runs on your computer

The server talks to Blender on your machine, so it doesn't run in Claude chat on the web or mobile.

## Setup

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and Blender.
2. Run `uv sync --frozen` from the fork repository root to cache dependencies for Python 3.11.
3. Install this fork's `addon.py` in Blender preferences. Enable it and click **Start MCP Server** in the sidebar.
4. Enable the plugin in Claude.

5. Ask Claude to build something.

If you added the server by hand before (`claude mcp add blender …`), remove that entry so Claude doesn't see the tools twice.

## Tools

| Tool | What it does |
|---|---|
| `get_addon_status` | Blender version, addon version, and which libraries and generators are switched on |
| `get_scene_info` | Objects in the scene with their positions and sizes |
| `execute_blender_code` | Runs Python inside Blender with the full `bpy` API |
| `look` | Viewport screenshots from any angle, and renders |
| `search_assets`, `import_asset` | Find and import models, textures and HDRIs from Poly Haven, Sketchfab and Poly Pizza |
| `generate_3d` | Generates one textured model from text or an image (Hyper3D Rodin, Hunyuan3D, Meshy, Tripo) |
| `generate_gaussian_world` | Generates a Gaussian-splat world with World Labs |
| `generate_image` | Generates an image with Nano Banana, or finishes the camera's shot into a realistic still, saved as a file |
| `generate_video` | Turns the camera's animation into a realistic video with MiniMax H3, saved as a file |

## What it runs, sends and fetches

- **Runs**: the fork wheel `vendor/mcp_for_blender-2.5.0-py3-none-any.whl` with `uvx --offline` and cached dependencies.
- **Blender**: the server connects to the addon over a local socket (`localhost:9876` by default). `execute_blender_code` runs arbitrary Python in Blender, so save your work. The socket has no authentication, so keep it on `localhost`.
- **Asset libraries**: when you switch them on in the addon, Blender searches and downloads from Poly Haven (`api.polyhaven.com`), Sketchfab (`api.sketchfab.com`, with your API key) and Poly Pizza (`api.poly.pizza`, with your API key). Search results show thumbnails from those services.
- **3D generation**: when you switch a generator on, Blender sends your prompt or image to that provider with your own API key: Hyper3D Rodin (`hyperhuman.deemos.com`, or `queue.fal.run` in fal.ai mode), Hunyuan3D (Tencent Cloud), Meshy (`api.meshy.ai`), Tripo (`openapi.tripo3d.ai`, or `openapi.tripo3d.com` for China accounts) or World Labs (`api.worldlabs.ai`). Image and video generation upload their inputs (your images, and a quick render of the camera's view) to fal.ai storage (`rest.fal.ai`) and run on `queue.fal.run` with your fal.ai key.
- **Local files**: the server saves pending generation jobs locally.

API keys are stored in Blender's add-on preferences, not in this plugin.

## Support

[Report an issue](https://github.com/Axia-Labs-Inc/mcp-for-blender/issues).

## License

[GPL-3.0-or-later](https://github.com/Axia-Labs-Inc/mcp-for-blender/blob/axia-zero-telemetry/LICENSE).
