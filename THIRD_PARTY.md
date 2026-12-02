# Third-party content

The marketplace lists four plugins that are **not copied** into this repository: they are loaded
straight from their upstream repositories. `.github/workflows/sync-upstreams.yml` pins each one daily
(`sha` in marketplace.json) to the newest default-branch commit that touched its skills, so upstream
changes reach every session within a day, without review here.

| Plugin | Upstream | License |
|---|---|---|
| `agent-sprite-forge` | [0x0funky/agent-sprite-forge](https://github.com/0x0funky/agent-sprite-forge) | MIT |
| `gamedev` (skills list copied into `.claude-plugin/marketplace.json`) | [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) | Apache-2.0 (NOTICE in the upstream repo) |
| `playwright` (skills list in marketplace.json) | [microsoft/playwright](https://github.com/microsoft/playwright) | Apache-2.0 |
| `meowa` (skill `skills/game-assets`) | [Meowa-AI/meowa-skills](https://github.com/Meowa-AI/meowa-skills) | MIT |

Fetched at runtime:

- [`@playwright/mcp`](https://github.com/microsoft/playwright-mcp) `0.0.83` (Apache-2.0), started by
  `plugins/playwright-mcp/scripts/playwright-mcp.sh` (plugin `playwright-mcp`) through `npx`; the setup hook of
  `agent-plugin` uses the same version to install Chromium.
- PyPI packages `pillow`, `numpy`, `scipy`, `resvg-py` and each repo's own npm dependencies,
  installed by the SessionStart hook in cloud sessions only.

The `meowa` skill calls the paid Meowa API at `https://api.meowa.ai`, used under Meowa's own terms.

The Context7 MCP server (`plugins/context7/.mcp.json`) is a remote service of Upstash at
`https://mcp.context7.com/mcp` ([upstash/context7](https://github.com/upstash/context7), MIT), used under
Upstash's own terms.

The PixelLab MCP server (`plugins/pixellab/.mcp.json`) is a remote service at
`https://api.pixellab.ai/mcp`, used under PixelLab's own terms.

Copied into `plugins/agent-plugin/skills/` and synced daily by `.github/workflows/sync-upstreams.yml`
(upstream commits in `plugins/agent-plugin/licenses/*.UPSTREAM_COMMIT`):

| Skill | Upstream | License |
|---|---|---|
| `img2threejs` (the whole repository except `.git` and `.github`) | [img2threejs/img2threejs](https://github.com/img2threejs/img2threejs) | Apache-2.0 (`plugins/agent-plugin/licenses/img2threejs.LICENSE`) |
| `spritecast` (`skills/spritecast` only, into `plugins/agent-plugin/skills/spritecast`; its plugin hook is not copied) | [Sunghwan0112/spritecast](https://github.com/Sunghwan0112/spritecast) | MIT (`plugins/agent-plugin/licenses/spritecast.LICENSE`); its bundled animations are CC0 (Quaternius) |

`SECURITY-REVIEW.md` records the review of the copies shipped in versions 0.1.0–0.3.2.
