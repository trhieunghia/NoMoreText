from __future__ import annotations

from pathlib import Path

from app.analyzers.models import FileRecord
from app.analyzers.utils import hash_file


class FileIndexer:
    def walk_files(self, root_path: Path) -> list[Path]:
        return [
            path
            for path in root_path.rglob("*")
            if path.is_file()
            and path.suffix.lower() in {".kt", ".java", ".xml"}
            and ".gradle" not in path.name
        ]

    def classify(self, path: Path) -> str:
        if path.name == "AndroidManifest.xml":
            return "manifest"
        if "res/layout" in path.as_posix():
            return "layout"
        if "res/navigation" in path.as_posix():
            return "navigation"
        if "res/values" in path.as_posix() and path.name.startswith("strings"):
            return "strings"
        if path.suffix.lower() == ".kt":
            return "kotlin"
        if path.suffix.lower() == ".java":
            return "java"
        if path.suffix.lower() == ".xml":
            return "xml"
        return "unknown"

    def index(self, root_path: Path) -> list[FileRecord]:
        files = []
        for path in self.walk_files(root_path):
            files.append(
                FileRecord(
                    path=str(path),
                    file_type=self.classify(path),
                    hash=hash_file(path),
                    size_bytes=path.stat().st_size,
                )
            )
        return files

