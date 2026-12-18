# Kling AI MCP Plugin for AstrBot（可灵 AI 官方 MCP 插件）

Connect **AstrBot** directly to Kling AI's official Remote MCP servers for Mainland China (`klingai.com`) and Global (`kling.ai`), unlocking **Kling 4.5 Preview (可灵 4.5 Preview)** video/image generation, reusable Elements, omni-reference video, and motion control inside any AstrBot chat platform.

## Official Remote MCP Endpoints

- **China (可灵 AI 国内站)**: `https://klingai.com/mcp/plugin` ([Docs](https://klingai.com/mcp))
- **Global (Kling AI International)**: `https://kling.ai/mcp/plugin` ([Docs](https://kling.ai/mcp))
- **MCP Registry**: `io.github.klingai-dev/kling-ai`

## Highlights & Kling 4.5 Preview Capabilities

- **Kling 4.5 Preview (`kling-video-v4_5_preview`)**:
  - **3–45s continuous single-shot video** generation
  - **16K-token prompt comprehension** for complex scenes and character continuity
  - **`draft_to_final_video`**: generate fast `480p` drafts to validate framing/motion and upgrade seamlessly to `1080p` finals
- **Full Multimodal MCP Toolset**:
  - `who_am_i` (always inspect live models/options), `query_membership_and_credits`, `query_tasks`
  - `text_to_video`, `image_to_video`, `omni_ref_video`, `motion_control`, `draft_to_final_video`
  - `text_to_image`, `image_to_image`, `element_create`, `element_list`, `file_upload`

## How It Works in AstrBot

On startup (when `auto_sync_mcp_config` is `true`, defaulting to `region: "both"`), or when an admin runs `/kling setup [both|cn|global]`, this plugin registers **both** official Kling AI Remote MCP servers (`kling-ai-cn` for Mainland China and `kling-ai` for Global) into AstrBot's `data/mcp_server.json` without touching your other MCP servers:

- **Recommended (`oauth_mcp_remote`)**: Uses `npx -y mcp-remote <endpoint>` with OAuth 2.1 + PKCE + Dynamic Client Registration so users authenticate cleanly without manual API keys. Requires Node.js (`npx`) in the AstrBot runtime.
- **Direct HTTP (`bearer_http`)**: Registers Streamable HTTP (`transport: "streamable_http"`) with an optional `Authorization: Bearer <token>` header.

## Commands

- `/kling status` — Check registered Kling AI MCP endpoints in `mcp_server.json` and view quick tips.
- `/kling models` — View recommended Kling 4.5 Preview & multimodal MCP workflow steps.
- `/kling setup [cn|global|both]` *(Admin)* — Write/update `kling-ai-cn`, `kling-ai`, or both in `mcp_server.json`. After running, reload MCP servers in **AstrBot Dashboard → Tool Management → MCP Servers** (or restart AstrBot).
