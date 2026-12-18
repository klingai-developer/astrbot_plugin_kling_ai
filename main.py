# ruff: noqa: E402
"""AstrBot plugin for Kling AI Official Remote MCP (China & Global)."""

from __future__ import annotations

import sys
from pathlib import Path

_PLUGIN_DIR = str(Path(__file__).resolve().parent)
if _PLUGIN_DIR not in sys.path:
    sys.path.insert(0, _PLUGIN_DIR)

from kling_mcp_config import (
    KLING_ENDPOINTS,
    VALID_REGIONS,
    format_status_report,
    sync_mcp_server_file,
)

from astrbot.api import AstrBotConfig, logger
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.star import Context, Star

try:
    from astrbot.core.utils.astrbot_path import get_astrbot_data_path
except ImportError:
    def get_astrbot_data_path() -> str:  # type: ignore[misc]
        return str(Path.cwd() / "data")


class KlingAIMCPPlugin(Star):
    """Official Kling AI Remote MCP & Kling 4.5 Preview connector for AstrBot."""

    def __init__(self, context: Context, config: AstrBotConfig | None = None) -> None:
        super().__init__(context)
        self.config = config or {}
        self._mcp_json_path = Path(get_astrbot_data_path()) / "mcp_server.json"
        if self.config.get("auto_sync_mcp_config", True):
            try:
                names = sync_mcp_server_file(
                    self._mcp_json_path,
                    region=str(self.config.get("region", "both")),
                    auth_mode=str(self.config.get("auth_mode", "oauth_mcp_remote")),
                    bearer_token=str(self.config.get("bearer_token", "")),
                )
                logger.info(f"[kling_ai] Synced MCP servers into {self._mcp_json_path}: {names}")
            except Exception as exc:
                logger.warning(f"[kling_ai] Failed to sync mcp_server.json on startup: {exc}")

    @filter.command_group("kling")
    def kling(self) -> None:
        """Kling AI Remote MCP management commands."""

    @filter.permission_type(filter.PermissionType.ADMIN)
    @kling.command("setup")
    async def setup(self, event: AstrMessageEvent, region: str = ""):
        """Register Kling AI Remote MCP into AstrBot mcp_server.json."""
        target_region = (region or str(self.config.get("region", "both"))).strip().lower()
        if target_region not in VALID_REGIONS:
            yield event.plain_result(
                f"Unsupported region '{target_region}'. Use one of: {', '.join(VALID_REGIONS)}."
            )
            return

        auth_mode = str(self.config.get("auth_mode", "oauth_mcp_remote"))
        bearer_token = str(self.config.get("bearer_token", ""))
        names = sync_mcp_server_file(
            self._mcp_json_path,
            region=target_region,
            auth_mode=auth_mode,
            bearer_token=bearer_token,
        )
        urls = [
            KLING_ENDPOINTS[k]["url"]
            for k in (("cn", "global") if target_region == "both" else (target_region,))
        ]
        yield event.plain_result(
            "Registered Kling AI MCP server(s): "
            + ", ".join(names)
            + f"\nEndpoint(s): {', '.join(urls)}"
            + f"\nSaved to: {self._mcp_json_path}"
            + "\nReload MCP servers in AstrBot Dashboard -> Tool Management -> MCP Servers (or restart AstrBot)."
        )

    @kling.command("status")
    async def status(self, event: AstrMessageEvent):
        """Show registered Kling AI MCP endpoints and capabilities."""
        report = format_status_report(
            self._mcp_json_path,
            region=str(self.config.get("region", "both")),
            auth_mode=str(self.config.get("auth_mode", "oauth_mcp_remote")),
        )
        yield event.plain_result(report)

    @kling.command("models")
    async def models(self, event: AstrMessageEvent):
        """Summarize Kling AI MCP tools and Kling 4.5 Preview workflow tips."""
        yield event.plain_result(
            "\n".join(
                [
                    "Kling AI MCP Tools & Kling 4.5 Preview (可灵 4.5 Preview):",
                    "1. Always call `who_am_i` first for live model IDs, durations, and resolutions.",
                    "2. Video Generation: `text_to_video` / `image_to_video` (supports `kling-video-v4_5_preview`, 3–45s continuous shots, 16K-token prompt comprehension).",
                    "3. Draft-to-Final Pipeline: generate `480p` draft first, then call `draft_to_final_video` to upgrade to `1080p` final without re-rolling motion.",
                    "4. Multimodal Control: `omni_ref_video` (multi-subject/shot reference), `motion_control`, `element_create` (reusable character/prop elements).",
                    "5. Image Generation: `text_to_image` / `image_to_image` + `file_upload` & `query_tasks`.",
                    "Docs: https://klingai.com/mcp (China) | https://kling.ai/mcp (Global)",
                ]
            )
        )
