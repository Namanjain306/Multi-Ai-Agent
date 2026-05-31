import json
from pathlib import Path
from typing import Optional


class Memory:
    def __init__(self, file_path: str = "memory_store.json"):
        self.file_path = Path(file_path)
        self.db = self._load()

    def _load(self) -> dict[str, str]:
        if not self.file_path.exists():
            return {}

        try:
            data = json.loads(self.file_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}

        if not isinstance(data, dict):
            return {}

        return {str(query): str(result) for query, result in data.items()}

    def _save(self) -> None:
        self.file_path.write_text(
            json.dumps(self.db, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    @staticmethod
    def _normalize(query: str) -> str:
        return " ".join(str(query).strip().lower().split())

    def store(self, query: str, result: str) -> None:
        key = self._normalize(query)
        if not key:
            return

        self.db[key] = str(result)
        self._save()

    def get(self, query: str) -> Optional[str]:
        self.db = self._load()
        key = self._normalize(query)
        if not key:
            return None

        return self.db.get(key)

    def items(self) -> dict[str, str]:
        self.db = self._load()
        return dict(self.db)
