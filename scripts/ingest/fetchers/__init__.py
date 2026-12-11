"""Local inputs. Remote sources (GitHub, Jira, Confluence, Slack) arrive via MCP; see mcp_import.py."""

from scripts.ingest.fetchers.base import FetchContext
from scripts.ingest.fetchers.agent_chats import fetch_agent_chats
from scripts.ingest.fetchers.daily_note import fetch_daily_note_events
from scripts.ingest.fetchers.meetings import fetch_meetings

__all__ = ["FetchContext", "fetch_agent_chats", "fetch_daily_note_events", "fetch_meetings"]
