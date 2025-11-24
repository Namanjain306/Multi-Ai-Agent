# agentic-ai/mcp/tools/file_writer.py
# Simple helper to write text files and return status.

from pathlib import Path
from typing import Tuple

def write_file(filename: str, content: str) -> str:
    """
    Writes `content` to `filename` (overwrites if exists).
    Returns a friendly status string.
    """
    try:
        if not filename or not isinstance(filename, str):
            return "Error: invalid filename."

        p = Path(filename)
        p.parent.mkdir(parents=True, exist_ok=True)  # ensure directories exist
        p.write_text(content, encoding="utf-8")
        return f"OK: Wrote file '{p.as_posix()}'"
    except Exception as e:
        return f"Error writing file: {e}"
