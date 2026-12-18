import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from kling_mcp_config import (  # noqa: E402
    KLING_ENDPOINTS,
    build_server_entry,
    format_status_report,
    merge_mcp_server_config,
    sync_mcp_server_file,
)


class KlingMCPConfigTests(unittest.TestCase):
    def test_merge_preserves_existing_servers_and_adds_both(self) -> None:
        existing = {"mcpServers": {"weather": {"command": "uv", "args": ["run", "w.py"]}}}
        merged, updated = merge_mcp_server_config(existing, region="both")
        self.assertEqual(updated, ["kling-ai-cn", "kling-ai"])
        self.assertIn("weather", merged["mcpServers"])
        self.assertEqual(
            merged["mcpServers"]["kling-ai-cn"]["args"],
            ["-y", "mcp-remote", KLING_ENDPOINTS["cn"]["url"]],
        )
        self.assertEqual(
            merged["mcpServers"]["kling-ai"]["args"],
            ["-y", "mcp-remote", KLING_ENDPOINTS["global"]["url"]],
        )

    def test_bearer_http_mode(self) -> None:
        entry = build_server_entry("global", auth_mode="bearer_http", bearer_token="tok_123")
        self.assertEqual(entry["transport"], "streamable_http")
        self.assertEqual(entry["url"], "https://kling.ai/mcp/plugin")
        self.assertEqual(entry["headers"], {"Authorization": "Bearer tok_123"})

    def test_sync_default_registers_both_regions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mcp_file = Path(tmp) / "mcp_server.json"
            updated = sync_mcp_server_file(mcp_file)
            self.assertEqual(updated, ["kling-ai-cn", "kling-ai"])
            data = json.loads(mcp_file.read_text(encoding="utf-8"))
            self.assertIn("kling-ai-cn", data["mcpServers"])
            self.assertIn("kling-ai", data["mcpServers"])

    def test_sync_file_roundtrip_and_status_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mcp_file = Path(tmp) / "mcp_server.json"
            mcp_file.write_text(json.dumps({"mcpServers": {"keep": {"url": "https://example.com"}}}), encoding="utf-8")
            updated = sync_mcp_server_file(mcp_file, region="cn")
            self.assertEqual(updated, ["kling-ai-cn"])
            data = json.loads(mcp_file.read_text(encoding="utf-8"))
            self.assertIn("keep", data["mcpServers"])
            self.assertIn("kling-ai-cn", data["mcpServers"])
            report = format_status_report(mcp_file, region="cn", auth_mode="oauth_mcp_remote")
            self.assertIn("klingai.com/mcp/plugin", report)
            self.assertIn("kling-video-v4_5_preview", report)


if __name__ == "__main__":
    unittest.main()
