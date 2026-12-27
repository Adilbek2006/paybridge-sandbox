# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""PostgreSQL 16 without Docker, for tests and the demo (pip install -e ".[demo]"). Owner: Nurbol."""
from pathlib import Path


def start(folder: Path) -> tuple[object, str]:
    """Returns the server (keep a reference while it is needed) and its address."""
    import pixeltable_pgserver
    folder.mkdir(parents=True, exist_ok=True)
    server = pixeltable_pgserver.get_server(folder)
    return server, server.get_uri()
