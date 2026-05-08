from abc import ABC, abstractmethod
from dataclasses import asdict
from datetime import datetime
import json
import os
from pathlib import Path

from .exceptions import RecordNotFoundError
from .models import Item


class BaseRepository(ABC):
    @abstractmethod
    def create(self, data: dict) -> dict: ...

    @abstractmethod
    def read(self, record_id: str) -> dict: ...

    @abstractmethod
    def read_all(self) -> list[dict]: ...

    @abstractmethod
    def update(self, record_id: str, data: dict) -> dict: ...

    @abstractmethod
    def delete(self, record_id: str) -> None: ...


class JsonRepository(BaseRepository):
    def __init__(self, collection: str, data_dir: str = "data") -> None:
        self._path = Path(data_dir) / f"{collection}.json"
        self._path.parent.mkdir(parents=True, exist_ok=True)

    def create(self, data: dict) -> dict:
        records = self._load()
        item = Item(
            name=data["name"],
            description=data.get("description", ""),
        )
        record = asdict(item)
        records[record["id"]] = record
        self._save(records)
        return record

    def read(self, record_id: str) -> dict:
        records = self._load()
        if record_id not in records:
            raise RecordNotFoundError(record_id)
        return records[record_id]

    def read_all(self) -> list[dict]:
        return list(self._load().values())

    def update(self, record_id: str, data: dict) -> dict:
        records = self._load()
        if record_id not in records:
            raise RecordNotFoundError(record_id)
        record = records[record_id]
        for key, value in data.items():
            if key not in ("id", "created_at"):
                record[key] = value
        record["updated_at"] = datetime.now().isoformat()
        records[record_id] = record
        self._save(records)
        return record

    def delete(self, record_id: str) -> None:
        records = self._load()
        if record_id not in records:
            raise RecordNotFoundError(record_id)
        del records[record_id]
        self._save(records)

    def _load(self) -> dict:
        if not self._path.exists():
            return {}
        with open(self._path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save(self, records: dict) -> None:
        tmp_path = self._path.with_suffix(".tmp")
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, self._path)
