"""A tiny shopper-scoped persistent store for the memory lesson.

This is intentionally a local teaching stand-in. It is not a production
memory service, vector database, or ADK Memory Bank implementation.
"""

from __future__ import annotations

import json
import os
import fcntl
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any


class ScopedMemoryStore:
    """Persist short text facts under an explicit shopper/user scope."""

    def __init__(self, path: str | os.PathLike[str] | None = None):
        # A user-owned profile survives fresh notebook chats without sharing one
        # global /tmp file across Hub users. Verification supplies its own
        # temporary path explicitly.
        default = Path.home() / ".pydata-global-2026" / "memory.json"
        self.path = Path(path or os.getenv("PYDATA_MEMORY_PATH", default)).expanduser()

    @contextmanager
    def _locked(self):
        """Serialize kernels using the same profile, inside an owner-only directory."""
        self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        lock = self.path.with_suffix(self.path.suffix + '.lock')
        fd = os.open(lock, os.O_CREAT | os.O_RDWR, 0o600)
        try:
            os.fchmod(fd, 0o600)
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)

    def _read(self) -> dict[str, Any]:
        if not self.path.exists():
            return {}
        try:
            value = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        return value if isinstance(value, dict) else {}

    def _write(self, value: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, name = tempfile.mkstemp(prefix=self.path.name + '.', suffix='.tmp', dir=self.path.parent)
        temporary = Path(name)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as stream:
                os.fchmod(stream.fileno(), 0o600)
                json.dump(value, stream, indent=2, sort_keys=True)
                stream.flush()
                os.fsync(stream.fileno())
            temporary.replace(self.path)
        finally:
            temporary.unlink(missing_ok=True)

    def put(self, shopper_id: str, key: str, value: str) -> None:
        """Save one fact under one shopper scope."""

        if not shopper_id or not key:
            raise ValueError('A nonempty shopper ID and preference key are required.')
        with self._locked():
            data = self._read()
            data.setdefault(shopper_id, {})[key] = value
            self._write(data)

    def get(self, shopper_id: str, key: str) -> str | None:
        """Read one fact only from the requested shopper scope."""

        with self._locked():
            value = self._read().get(shopper_id, {}).get(key)
        return value if isinstance(value, str) else None

    def snapshot(self, shopper_id: str) -> dict[str, str]:
        with self._locked():
            value = self._read().get(shopper_id, {})
        return dict(value) if isinstance(value, dict) else {}

    def clear(self, shopper_id: str | None = None) -> None:
        """Clear one scope, or the whole local teaching store."""

        with self._locked():
            if shopper_id is None:
                self.path.unlink(missing_ok=True)
                return
            data = self._read()
            data.pop(shopper_id, None)
            self._write(data)
