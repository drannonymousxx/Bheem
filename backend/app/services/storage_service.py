import os
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional
from app.core.config import settings


class StorageService(ABC):
    @abstractmethod
    def save(self, file_bytes: bytes, project_id: str, dataset_id: str, extension: str) -> str:
        """Saves file bytes securely and returns the relative storage path."""
        pass

    @abstractmethod
    def save_document(self, file_bytes: bytes, project_id: str, document_id: str, extension: str) -> str:
        """Saves document bytes securely and returns the relative storage path."""
        pass

    @abstractmethod
    def get_path(self, relative_path: str) -> Path:
        """Returns resolved absolute Path object for a given relative storage path."""
        pass

    @abstractmethod
    def delete(self, relative_path: str) -> bool:
        """Deletes file from storage if present. Returns True if deleted, False if already absent."""
        pass

    @abstractmethod
    def exists(self, relative_path: str) -> bool:
        """Checks if file exists in storage."""
        pass


class LocalStorageService(StorageService):
    def __init__(self, base_dir: Optional[str] = None):
        # Base storage path relative to backend root or absolute
        raw_base = base_dir or settings.STORAGE_DIR
        self.base_path = Path(raw_base).resolve()
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _sanitize_extension(self, extension: str) -> str:
        ext = extension.lstrip(".").lower()
        if ext not in ["csv", "parquet"]:
            raise ValueError(f"Unsupported storage file extension: {ext}")
        return ext

    def _sanitize_document_extension(self, extension: str) -> str:
        ext = extension.lstrip(".").lower()
        if ext in ["markdown", "md"]:
            return "md"
        if ext not in ["pdf", "docx", "txt", "md"]:
            raise ValueError(f"Unsupported document storage file extension: {ext}")
        return ext

    def save(self, file_bytes: bytes, project_id: str, dataset_id: str, extension: str) -> str:
        ext = self._sanitize_extension(extension)
        # Store under projects/{project_id}/{dataset_id}.{ext} using generated safe name
        rel_dir = Path("projects") / project_id
        target_dir = (self.base_path / rel_dir).resolve()
        
        # Security check: Ensure target directory does not escape base_path
        if not target_dir.is_relative_to(self.base_path):
            raise ValueError("Path traversal attempt detected in project storage path.")

        target_dir.mkdir(parents=True, exist_ok=True)

        filename = f"{dataset_id}.{ext}"
        target_file = (target_dir / filename).resolve()
        if not target_file.is_relative_to(self.base_path):
            raise ValueError("Path traversal attempt detected in filename.")

        with open(target_file, "wb") as f:
            f.write(file_bytes)

        # Return relative path for database storage
        return str(rel_dir / filename).replace("\\", "/")

    def save_document(self, file_bytes: bytes, project_id: str, document_id: str, extension: str) -> str:
        ext = self._sanitize_document_extension(extension)
        rel_dir = Path("projects") / project_id / "documents"
        target_dir = (self.base_path / rel_dir).resolve()

        if not target_dir.is_relative_to(self.base_path):
            raise ValueError("Path traversal attempt detected in document storage path.")

        target_dir.mkdir(parents=True, exist_ok=True)

        filename = f"{document_id}.{ext}"
        target_file = (target_dir / filename).resolve()
        if not target_file.is_relative_to(self.base_path):
            raise ValueError("Path traversal attempt detected in document filename.")

        with open(target_file, "wb") as f:
            f.write(file_bytes)

        return str(rel_dir / filename).replace("\\", "/")

    def save_artifact(self, file_bytes: bytes, project_id: str, artifact_id: str, extension: str = "joblib") -> str:
        ext = extension.lstrip(".").lower()
        if ext not in ["joblib", "pkl", "json"]:
            raise ValueError(f"Unsupported artifact extension: {ext}")

        rel_dir = Path("projects") / project_id / "models"
        target_dir = (self.base_path / rel_dir).resolve()

        if not target_dir.is_relative_to(self.base_path):
            raise ValueError("Path traversal attempt detected in artifact storage path.")

        target_dir.mkdir(parents=True, exist_ok=True)

        filename = f"{artifact_id}.{ext}"
        target_file = (target_dir / filename).resolve()
        if not target_file.is_relative_to(self.base_path):
            raise ValueError("Path traversal attempt detected in artifact filename.")

        with open(target_file, "wb") as f:
            f.write(file_bytes)

        return str(rel_dir / filename).replace("\\", "/")


    def get_path(self, relative_path: str) -> Path:
        # Sanitize relative path
        clean_rel = Path(relative_path)
        resolved_file = (self.base_path / clean_rel).resolve()
        if not resolved_file.is_relative_to(self.base_path):
            raise ValueError("Path traversal attempt detected when resolving file path.")
        return resolved_file

    def delete(self, relative_path: str) -> bool:
        try:
            target_file = self.get_path(relative_path)
            if target_file.exists() and target_file.is_file():
                os.remove(target_file)
                return True
            return False
        except Exception:
            # If path resolving or deleting fails safely return False
            return False

    def exists(self, relative_path: str) -> bool:
        try:
            target_file = self.get_path(relative_path)
            return target_file.exists() and target_file.is_file()
        except Exception:
            return False
