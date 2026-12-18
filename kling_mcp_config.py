"""Pure configuration helpers for integrating Kling AI Official Remote MCP into AstrBot."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

KLING_ENDPOINTS: dict[str, dict[str, str]] = {
    "cn": {
        "server_name": "kling-ai-cn",
        "url": "https://klingai.com/mcp/plugin",
        "docs": "https://klingai.com/mcp",
        "label": "可灵 AI 国内版 (klingai.com)",
    },
    "global": {
        "server_name": "kling-ai",
        "url": "https://kling.ai/mcp/plugin",
        "docs": "https://kling.ai/mcp",
        "label": "Kling AI Global (kling.ai)",
    },
}

VALID_REGIONS = ("cn", "global", "both")
VALID_AUTH_MODES = ("oauth_mcp_remote", "bearer_http")


def selected_regions(region: str) -> list[str]:
    """Expand a region setting into ordered endpoint keys."""
    normalized = (region or "both").strip().lower()
    if normalized not in VALID_REGIONS:
        raise ValueError(
            f"Unsupported region {region!r}; expected one of {VALID_REGIONS}."
        )
    return ["cn", "global"] if normalized == "both" else [normalized]


def build_server_entry(
    region_key: str,
    auth_mode: str = "oauth_mcp_remote",
    bearer_token: str = "",
) -> dict[str, Any]:
    """Build one AstrBot mcp_server.json entry for the target Kling AI region."""
    if region_key not in KLING_ENDPOINTS:
        raise ValueError(f"Unknown Kling region key: {region_key!r}")
    mode = (auth_mode or "oauth_mcp_remote").strip()
    if mode not in VALID_AUTH_MODES:
        raise ValueError(
            f"Unsupported auth_mode {auth_mode!r}; expected one of {VALID_AUTH_MODES}."
        )

    url = KLING_ENDPOINTS[region_key]["url"]
    if mode == "bearer_http":
        entry: dict[str, Any] = {
            "active": True,
            "transport": "streamable_http",
            "url": url,
            "timeout": 120,
        }
        token = (bearer_token or "").strip()
        if token:
            entry["headers"] = {"Authorization": f"Bearer {token}"}
        return entry

    return {
        "active": True,
        "command": "npx",
        "args": ["-y", "mcp-remote", url],
        "env": {"npm_config_yes": "true"},
    }


def merge_mcp_server_config(
    existing: dict[str, Any] | None,
    *,
    region: str = "both",
    auth_mode: str = "oauth_mcp_remote",
    bearer_token: str = "",
) -> tuple[dict[str, Any], list[str]]:
    """Return an updated mcp_server.json dict preserving unrelated servers."""
    doc: dict[str, Any] = dict(existing) if isinstance(existing, dict) else {}
    servers = doc.get("mcpServers")
    merged_servers: dict[str, Any] = dict(servers) if isinstance(servers, dict) else {}

    updated_names: list[str] = []
    for key in selected_regions(region):
        name = KLING_ENDPOINTS[key]["server_name"]
        merged_servers[name] = build_server_entry(
            key, auth_mode=auth_mode, bearer_token=bearer_token
        )
        updated_names.append(name)

    doc["mcpServers"] = merged_servers
    return doc, updated_names


def sync_mcp_server_file(
    mcp_json_path: Path,
    *,
    region: str = "both",
    auth_mode: str = "oauth_mcp_remote",
    bearer_token: str = "",
) -> list[str]:
    """Read, merge, and write AstrBot's mcp_server.json atomically."""
    mcp_json_path.parent.mkdir(parents=True, exist_ok=True)
    existing: dict[str, Any] = {}
    if mcp_json_path.exists():
        raw = mcp_json_path.read_text(encoding="utf-8").strip()
        if raw:
            loaded = json.loads(raw)
            if not isinstance(loaded, dict):
                raise ValueError(f"{mcp_json_path} must contain a JSON object.")
            existing = loaded

    merged, updated_names = merge_mcp_server_config(
        existing,
        region=region,
        auth_mode=auth_mode,
        bearer_token=bearer_token,
    )
    tmp_path = mcp_json_path.with_suffix(".json.tmp")
    tmp_path.write_text(
        json.dumps(merged, ensure_ascii=False, indent=4) + "\n", encoding="utf-8"
    )
    os.replace(tmp_path, mcp_json_path)
    return updated_names


def format_status_report(
    mcp_json_path: Path,
    *,
    region: str,
    auth_mode: str,
) -> str:
    """Format a concise status and setup guide for chat output."""
    configured: list[str] = []
    if mcp_json_path.exists():
        try:
            data = json.loads(mcp_json_path.read_text(encoding="utf-8"))
            servers = data.get("mcpServers", {})
            if isinstance(servers, dict):
                for ep in KLING_ENDPOINTS.values():
                    name = ep["server_name"]
                    if name in servers:
                        state = "active" if servers[name].get("active", True) else "inactive"
                        configured.append(f"- {name} ({state}): {ep['url']}")
        except Exception:
            configured = []

    lines = [
        "Kling AI Official Remote MCP (AstrBot)",
        f"Configured region: {region} | Auth mode: {auth_mode}",
        f"MCP config file: {mcp_json_path}",
    ]
    if configured:
        lines.append("Registered Kling MCP entries:")
        lines.extend(configured)
    else:
        lines.append("No Kling MCP entries registered yet. Run /kling setup [cn|global|both].")

    lines.extend(
        [
            "",
            "Highlights (Kling 4.5 Preview / 可灵 4.5 Preview):",
            "- kling-video-v4_5_preview: 3–45s continuous single-shot video & 16K-token prompt comprehension",
            "- draft_to_final_video: fast 480p preview drafts upgraded seamlessly to 1080p finals",
            "- Full MCP toolset: text_to_image, image_to_image, text_to_video, image_to_video, omni_ref_video, motion_control, element_create",
            "Reload MCP clients in AstrBot Dashboard -> Tool Management -> MCP Servers after setup.",
        ]
    )
    return "\n".join(lines)
