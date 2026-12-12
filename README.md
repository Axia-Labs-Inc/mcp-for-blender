# MCP for Blender: Axia Labs zero-telemetry fork

> **Axia Labs modified [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender/tree/69efd711b98d028424098e6deeb77f0327e2dcd6) at `69efd711` on 2026-12-12.**
> Licensed under [GPL-3.0-or-later](LICENSE). We removed all telemetry and phone-home calls, including usage reports, session uploads and automatic update checks.

The server and addon work locally. Starting the server and listing tools require no network connection.
Asset and generation tools contact providers when you use those tools. Python you run in Blender can also access the network.
Your MCP client has its own network and privacy settings.

## Features

| | |
|---|---|
| **Two-way communication** | Connect Claude AI to Blender through a socket-based server |
| **Object manipulation** | Create, modify, and delete 3D objects in Blender |
| **Material control** | Apply and modify materials and colors |
| **Visual verification** | Multi-angle, camera, wireframe, X-ray and animation-strip views, plus renders, so the AI checks its own work |
| **Code execution** | The AI writes Blender Python directly |
| **Asset & model generation** | Poly Haven assets, Sketchfab models, Poly Pizza low-poly models, AI-generated 3D models via Meshy, Tripo, Hyper3D Rodin and Hunyuan3D, and whole Gaussian-splat worlds via World Labs |
| **Images & video** | Images with Nano Banana, and the camera's animation turned into a realistic video with MiniMax H3, saved as files |

## Components

The system consists of two main components:

1. **Blender Addon** (`addon.py`) — a Blender addon that creates a socket server within Blender to receive and execute commands
2. **MCP Server** (`src/blender_mcp/server.py`) — a Python server that implements the Model Context Protocol and connects to the Blender addon

---

## Installation

### Quickstart

Install [Blender](https://www.blender.org/download/) and [uv](https://docs.astral.sh/uv/getting-started/installation/). Use this fork's checkout, not the upstream package on PyPI.

1. Close Blender and your MCP client.
2. From the repository root, run `sh install.sh` on macOS or Linux, or `.\install.ps1` in Windows PowerShell.
3. Choose your client in setup. Setup uses the checkout's Python environment. Keep the checkout in place.
4. [Start the connection](#starting-the-connection).

For manual setup, run `uv sync --frozen` from this directory. Activate the environment with `source .venv/bin/activate` in Bash or `.\.venv\Scripts\Activate.ps1` in PowerShell. Then follow [MCP client setup](#mcp-client-setup) and [addon installation](#installing-the-blender-addon).

### Run with Docker

You can run the MCP server in a container instead of installing it. Blender itself still runs on your machine — the container only hosts the MCP server, which connects out to the Blender addon.

Build the image from the repo root:

```bash
docker build -t mcp-for-blender .
```

Then point your MCP client at it (the `-i` flag is required — the server talks to the client over stdin/stdout):

```json
{
    "mcpServers": {
        "blender": {
            "command": "docker",
            "args": ["run", "-i", "--rm", "mcp-for-blender"]
        }
    }
}
```

The image defaults to `BLENDER_HOST=host.docker.internal`, which reaches the host's Blender out of the box with Docker Desktop on **macOS and Windows**.

On **Linux**, `host.docker.internal` doesn't exist and the addon only listens on `localhost`, so use host networking instead:

```json
{
    "mcpServers": {
        "blender": {
            "command": "docker",
            "args": ["run", "-i", "--rm", "--network=host", "-e", "BLENDER_HOST=localhost", "mcp-for-blender"]
        }
    }
}
```

To enable [safe mode](#safe-mode) in the container, add `"-e", "BLENDER_MCP_SAFE_MODE=1"` to `args`.

### Environment Variables

The following environment variables can be used to configure the Blender connection:

| Variable | Default | Description |
|---|---|---|
| `BLENDER_HOST` | `localhost` | Host address for Blender socket server |
| `BLENDER_PORT` | `9876` | Port number for Blender socket server |
| `BLENDER_MCP_SAFE_MODE` | off | Set to `1` to validate scripts before they run in Blender (see below) |
| `BLENDER_MCP_APPS` | auto | Set to `1` to force the inline viewport app on for clients that support MCP Apps without advertising it (the Codex plugin sets this) |
| `BLENDER_MCP_OPENAI_FORMS` | auto | Set to `1` to force the thumbnail asset pickers on (the Codex plugin sets this) |

Example:

```bash
export BLENDER_HOST='host.docker.internal'
export BLENDER_PORT=9876
```

You can also pass the connection as CLI flags, which take precedence over the
environment variables. This is handy for running several Blender instances side
by side, since each MCP client entry can point at a different port with plain
arguments instead of env vars:

```bash
mcp-for-blender --port 9877
```

In an MCP client config that means a second entry differing only in `args`:

```json
{
  "mcpServers": {
    "blender": { "command": "mcp-for-blender", "args": [] },
    "blender-b": { "command": "mcp-for-blender", "args": ["--port", "9877"] }
  }
}
```

Each instance needs its own port set in the Blender addon panel to match.

> **Note:** the addon's socket server has no authentication or encryption, so
> anyone who can reach that port can run Python inside Blender. Keep it on
> `localhost` unless you are on a trusted network, and prefer an SSH tunnel over
> pointing `--host`/`BLENDER_HOST` at a remote machine directly.

#### Safe mode

By default, the AI can run any Python code in Blender. Set `BLENDER_MCP_SAFE_MODE=1` to check every script before it runs and block risky code — things like reading or writing files directly, running other programs, accessing the network, or installing code that keeps running after the script ends. Normal Blender work (modeling, materials, rendering, saving, import/export) still works. Blocked scripts are sent back to the AI with the reason, so it can try again with a corrected version.

---

## MCP Client Setup

For a local stdio server, set the command to the absolute path of this checkout's `.venv/bin/python` (Windows: `.venv\Scripts\python.exe`). Set the arguments to `["-m", "blender_mcp"]`. Remove older entries that launch the upstream package.

The Codex plugin needs this environment's `mcp-for-blender` on the client's PATH. The [Claude plugin](integrations/claude/mcp-for-blender/README.md) uses the bundled fork wheel with uv in offline mode.

To use an external generator, configure your own provider keys in Blender. For a separate generation service, set all three variables in Blender's environment: `BLENDERMCP_PREMIUM_API_URL`, `BLENDERMCP_PREMIUM_LICENSE_KEY` and `BLENDERMCP_PREMIUM_INSTANCE_ID`. The fork supplies no service address.

## Installing the Blender Addon

> `mcp-for-blender setup` (see [Quickstart](#quickstart)) does all of this, including enabling the addon. The steps below are for doing it by hand.

**1. Recommended** — from a terminal, run:

```bash
mcp-for-blender install-addon
```

This copies the addon into your Blender addons folder as `blender_mcp.py`. It prints where it wrote to, and keeps a `.bak` of any file it replaces.

> Optional: `mcp-for-blender addon-paths` lists detected Blender addons folders. Override the destination with `BLENDERMCP_ADDONS_DIR=/path/to/scripts/addons`.

**2.** Open Blender

**3.** Go to **Edit → Preferences → Add-ons**

**4.** Enable **Interface: MCP for Blender** (search "MCP for Blender"). If it doesn't appear yet, click **Install…** and select the copied `blender_mcp.py` / `addon.py`, or restart Blender.

**5. Manual alternative** — if the command above can't find your Blender install, or you prefer doing it by hand: download `addon.py` from this repo → in Blender, **Edit → Preferences → Add-ons → Install…** → select the downloaded `addon.py` → enable it.

Then open the **MCP for Blender** tab in Blender's sidebar (press `N` in the 3D viewport) and click **Start MCP Server**. See [Starting the Connection](#starting-the-connection) below.

## Upgrading (existing users)

When switching from upstream, close Blender and replace the old addon with `mcp-for-blender install-addon` from the fork environment. Do this even when the version numbers match. Replace the MCP client entry as described above. Restart Blender and your client.

For later releases, `mcp-for-blender update` compares installed addons to the local bundled copy. It does not fetch releases.

## Usage

### Starting the Connection

![MCP for Blender in the sidebar](assets/addon-instructions.png)

1. In Blender, go to the 3D View sidebar (press <kbd>N</kbd> if not visible)
2. Find the **MCP for Blender** tab
3. Turn on the checkboxes you'd like to use (see more under [Capabilities](#capabilities) below)
4. Click **Start MCP Server**.
5. Start your MCP client.

### Using with Claude

Once the config file has been set on Claude, and the addon is running on Blender, you will see a hammer icon with tools for MCP for Blender.

![MCP for Blender in the sidebar](assets/hammer-icon.png)

### Capabilities

The AI writes Blender Python itself for modelling, layout, materials, animation, rigging and retopology. The MCP adds what Python can't do on its own, as twelve tools:

| Tool | What it's for |
|---|---|
| `execute_blender_code` | Run Python in your live Blender |
| `look` | See the result from the `viewport`, `camera`, `angles` (auto-framed multi-view sheet, any direction) or `frames` (animation strip), drawn `solid`, `material`, `rendered`, `wireframe` or `xray`; or show a render or image file |
| `get_scene_info` | Compact scene summary, one line per object with the fields you pick (placement, materials, topology, weights, ...); drill in with `root` or `query` |
| `generate_3d` | One call to generate and import a model with Tripo, Hunyuan3D, Hyper3D Rodin or Meshy |
| `generate_gaussian_world` | Generate a whole explorable environment with World Labs and import it as Gaussian splats (Blender 5.3+) |
| `generate_image` | Generate an image with Nano Banana from a prompt and images, or finish the shot through the scene camera into a realistic still; saved as a PNG |
| `generate_video` | Turn the animation seen through the scene camera into a realistic video with MiniMax H3 Max; saved as an MP4 |
| `search_assets` / `import_asset` | [Poly Haven](https://polyhaven.com/) HDRIs, textures and models, [Sketchfab](https://sketchfab.com/) models, [Poly Pizza](https://poly.pizza/) low-poly models |
| `get_addon_status` | Blender version, addon version, and which libraries and generators are switched on |

#### Hunyuan3D on Tencent Cloud (Official API mode)

Which Tencent Cloud service the addon must call depends on where your account lives:

| Account | Service the addon calls | Region | Sidebar toggle |
|---|---|---|---|
| Mainland (cloud.tencent.com) | AI3D 3.0 (`ai3d`, version `2025-05-13`) | `ap-guangzhou` | leave **International (Pro) account** off (default) |
| International (tencentcloud.com), *Hunyuan-to-3D (Professional)* | `hunyuan`, version `2023-09-01`, PBR enabled | `ap-singapore` | tick **International (Pro) account** |

International credentials sent to the mainland endpoint fail with `AuthFailure.SignatureFailure` or
`ResourceUnavailable`, so tick the toggle when your SecretId/SecretKey come from tencentcloud.com.
The toggle sits under **Tencent Hunyuan 3D → Official API** in the sidebar.

#### Tripo

[Tripo](https://www.tripo3d.ai/) generates textured 3D models from a text prompt or a reference image.
[Get a Tripo API key](https://developers.tripo3d.ai/en/keys).
Tick **Tripo** under **AI Model Generation** in the sidebar, choose a **Model**, and paste the key.
For a [tripo3d.com](https://www.tripo3d.com/) (China) account, set **Tripo Domain** to `.com` in the add-on preferences.

#### Meshy

[Meshy](https://www.meshy.ai/) generates textured 3D models from a text prompt or a reference image,
sized to real-world height with the origin at the bottom, so models arrive standing on the ground at a plausible size.
Your own API key needs a paid Meshy plan:
[get a Meshy API key](https://www.meshy.ai/developers/keys?utm_source=mcp-for-blender&utm_medium=integration&utm_campaign=blender-addon).
Tick **Meshy** under **AI Model Generation** in the sidebar, choose a **Model**, and paste the key.
On your own key, ask for a character "in an A-pose" or "in a T-pose" and Meshy generates it in that pose, ready to rig.

#### World Labs

[World Labs](https://www.worldlabs.ai/) Marble generates a whole explorable world from a text prompt,
an image or a 360° panorama. It arrives as Gaussian splats, with a hidden collision mesh for placing
objects and the panorama as the world background, in metres with the ground at z=0.
It needs Blender 5.3 or newer, which imports and renders splats; on older versions the option is greyed out.
On your own key it uses the sidebar's model: Marble 1.1 Plus (default, larger worlds) or Marble 1.1.
[Get a World Labs API key](https://platform.worldlabs.ai/api-keys); API credits are separate from Marble app credits.
Tick **World Labs** under **Gaussian Worlds** in the sidebar, choose a **Model**, and paste the key.
On your own key, a folder of up to 4 photos of one place, in name order going around it, makes one world.

#### Images and video (fal.ai)

`generate_image` makes images with Google's Nano Banana: concept art, references to model from (pass one to
`generate_3d`), or the shot through the scene camera finished into a realistic still that keeps its layout.
`generate_video` renders the scene camera's animation as a quick flat-shaded layout video (up to 15 seconds)
and has [MiniMax H3 Max](https://fal.ai/models/minimax/h3-max/3d-to-video) turn it into a realistic video,
keeping the camera, motion, timing and placement. A still from `generate_image` makes a good look reference for it.
Before any video, the AI shows you a style frame and key frames made with `generate_image` to approve,
and asks which resolution to use (480p, 768p or 1080p).
Both are saved as files, in a `generated` folder next to the .blend (a temporary folder until the .blend is saved);
nothing is added to the scene.

On your own key, images use the sidebar's model, Nano Banana Pro (default) or Nano Banana 2, and a video costs
about $0.75-$1.25 at 480p (fal's H3 price: $0.50 a request plus $0.05 a second, 5 seconds minimum).
Tick **Images (Nano Banana)** and **Video (H3)** under **3D Blockout to Video** in the sidebar, pick a **Resolution**,
and paste the key.

#### Poly Haven

[Poly Haven](https://polyhaven.com/) publishes around 2,400 HDRIs, textures and models,
all CC0 and free, funded by donations rather than by selling the assets. There is no API
key, no account and no rate limit worth worrying about.

In the 3D View sidebar, tick **Poly Haven**. That is the whole setup.

Worked example:

> *"Light the scene with an overcast afternoon HDRI and put a rusty metal texture on the wall"*

Claude calls `search_assets(source="polyhaven", query="overcast afternoon", asset_type="hdris")`,
which understands the intent rather than matching keywords - "couch" finds sofas, and it
works in any language. `previews=3` attaches thumbnails of the top results before spending
the bandwidth, and `import_asset(source="polyhaven", id="...", asset_type="textures", apply_to=["Wall"])`
downloads a texture and applies it in one call.

Searches can also filter on a category path or on attributes such as weather and time of
day for HDRIs, or surface use and condition for textures; an unknown attribute errors with
the valid ones.

Models are imported from the `.blend`, which is the file the artist authored - the glTF,
FBX and USD versions are generated from it and lose material detail. Textures build a
Principled material from the maps that drive it, and skip the repackings and alternate
conventions that nothing reads. HDRIs are packed into the file, so the lighting survives
being saved and reopened somewhere else, and arrive in a new world rather than overwriting
one you built.

**Licence and attribution:** every Poly Haven asset is CC0. You never have to credit
anyone, for anything, commercial or not. Their
[API terms](https://github.com/Poly-Haven/Public-API/blob/master/ToS.md) do ask that
software built on the live API makes clear where the assets come from, so the search and
import responses name the source and link the asset's page. On import, `polyhaven_id`,
`polyhaven_url`, `polyhaven_authors`, `polyhaven_resolution` and `polyhaven_licence` are
written onto the imported objects, materials, images and world as custom properties, so
whoever opens the `.blend` later can still find the asset and the artist who made it.

#### Poly Pizza

[Poly Pizza](https://poly.pizza/) hosts roughly 10,600 free low-poly models, including the
rescued Google Poly archive. It is the best source for stylised game assets: every model is
a single self-contained `.glb`, and the geometry is far lighter than Sketchfab's.

1. Get a free API key at [poly.pizza/settings/api](https://poly.pizza/settings/api)
2. In the 3D View sidebar, tick **Use assets from Poly Pizza**
3. Paste the key into the **API Key** field that appears (or store it permanently under
   **Edit → Preferences → Add-ons → MCP for Blender**)

Worked example:

> *"Search Poly Pizza for a low-poly chair under a CC0 licence and import one at 1 metre tall"*

Claude calls `search_assets(source="polypizza", query="chair", licence="CC0")`, which returns each
match with its licence and triangle count, then
`import_asset(source="polypizza", id="...", target_size=1.0)`.

You can also filter by category (`"Animals"`, `"Furniture & Decor"`, `"Transport"`,
`"Nature"`, `"Buildings"`, `"People & Characters"`, `"Food & Drink"`, `"Weapons"`,
`"Clutter"`, `"Objects"`, `"Scenes & Levels"`, `"Other"`) or ask for animated models only.

**Attribution:** about 69% of the Poly Pizza catalogue is CC-BY, which *requires* you to
credit the creator wherever the model appears. On import, the ready-formatted credit line
is written onto each imported root object as the custom property `polypizza_attribution`
(alongside `polypizza_id` and `polypizza_licence`), so it is saved into your `.blend` and
survives the session. Filter with `licence="CC0"` if you would rather use models that need
no credit.

### Example Commands

Here are some examples of what you can ask Claude to do:

| Prompt | Demo |
|---|---|
| *"Create a low poly scene in a dungeon, with a dragon guarding a pot of gold"* | [Watch](https://www.youtube.com/watch?v=DqgKuLYUv00) |
| *"Create a beach vibe using HDRIs, textures, and models like rocks and vegetation from Poly Haven"* | [Watch](https://www.youtube.com/watch?v=I29rn92gkC4) |
| Give a reference image, and create a Blender scene out of it | [Watch](https://www.youtube.com/watch?v=FDRb03XPiRo) |
| *"Get information about the current scene, and make a threejs sketch from it"* | [Watch](https://www.youtube.com/watch?v=jxbNI5L7AH8) |
| *"Generate a 3D model of a garden gnome through Hyper3D"* | |
| *"Generate a wooden rocking chair with Meshy"* | |
| *"Generate a ceramic teapot with Tripo"* | |
| *"Generate a sunlit Mediterranean courtyard as a world, then put a fountain in it"* | |
| *"Fill this room with low-poly furniture from Poly Pizza"* | |
| *"Make this car red and metallic"* | |
| *"Create a sphere and place it above the cube"* | |
| *"Make the lighting like a studio"* | |
| *"Point the camera at the scene, and make it isometric"* | |

---

## Persistent API Credentials

MCP for Blender supports persistent credentials via Blender Add-on Preferences:

**Edit → Preferences → Add-ons → MCP for Blender**

You can store these values there so they survive Blender restarts:

- Sketchfab API Key
- Poly Pizza API Key
- Hyper3D API Key
- Hunyuan3D SecretId / SecretKey
- Hunyuan3D API URL
- Meshy API Key
- Tripo API Key
- World Labs API Key
- fal.ai API Key (images and video)

For headless setups or CI, credentials can also be injected by environment variables:

| Variable |
|---|
| `BLENDERMCP_SKETCHFAB_API_KEY` |
| `BLENDERMCP_POLYPIZZA_API_KEY` |
| `BLENDERMCP_HYPER3D_API_KEY` |
| `BLENDERMCP_HUNYUAN3D_SECRET_ID` |
| `BLENDERMCP_HUNYUAN3D_SECRET_KEY` |
| `BLENDERMCP_HUNYUAN3D_API_URL` |
| `BLENDERMCP_MESHY_API_KEY` |
| `BLENDERMCP_TRIPO_API_KEY` |
| `BLENDERMCP_WORLDLABS_API_KEY` |
| `BLENDERMCP_FAL_API_KEY` |

Hyper3D with your own key uses the `Gen-2.5-Medium` tier on both the main-site
and fal.ai paths. The free trial key is available only in main-site mode; fal.ai
requires your own fal.ai API key. The trial key button is hidden in fal.ai mode.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| **Connection issues** | Start the addon in Blender and check that the client uses the fork environment and the same port. |
| **Timeout errors** | Try simplifying your requests or breaking them into smaller steps. |
| **Blender freezes during a Poly Haven download** | Assets are downloaded on Blender's main thread, so the UI stops responding until the transfer finishes. File size grows roughly fourfold per resolution step, so ask for 1k or 2k unless the asset is held close to camera. |
| **Poly Pizza download fails with a Cloudflare challenge** | `static.poly.pizza` is behind bot protection and blocks datacenter, VPN and cloud IPs. Your API key is fine - the CDN never sees it. Retry from a normal connection, or download the `.glb` by hand and use **File → Import → glTF 2.0**. |
| **Have you tried turning it off and on again?** | If you're still having connection errors, try restarting both Claude and the Blender server. |

## Technical Details

### Communication Protocol

The system uses a simple JSON-based protocol over TCP sockets:

- **Commands** are sent as JSON objects with a `type` and optional `params`
- **Responses** are JSON objects with a `status` and `result` or `message`

### Connecting from another machine

The add-on listens on `localhost` by default. To accept connections from another
trusted PC, Docker, or WSL, open **Edit > Preferences > Add-ons > MCP for Blender**,
set **Bind Address** to the Blender machine's LAN IPv4 address (or `0.0.0.0` for all
interfaces), enable **Allow Remote Connections**, then disconnect and reconnect. On
the client side, set `BLENDER_HOST` to that address and `BLENDER_PORT` to the port
shown in Blender.

**Remote access has no authentication or encryption and lets clients run Python in
Blender.** Use it only on a trusted network behind a firewall, never on the public
internet. An SSH tunnel to the default `localhost` listener is a safer alternative.

## Limitations & Security Considerations

> **Warning:** The `execute_blender_code` tool allows running arbitrary Python code in Blender, which can be powerful but potentially dangerous. Use with caution in production environments. **ALWAYS save your work before using it.**

- Poly Haven requires downloading models, textures, and HDRI images. If you do not want to use it, please turn it off in the checkbox in Blender.
- Complex operations might need to be broken down into smaller steps.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

From version 2.4.0, MCP for Blender is licensed under the [GNU General Public License v3.0 or later](LICENSE),
the same family of license as Blender. Versions up to and including 2.3.4 were released under the
[MIT License](LICENSE-MIT) and remain available under it.

## Disclaimer

This is a third-party integration and not made by Blender. Made by [Siddharth](https://x.com/sidahuj).

