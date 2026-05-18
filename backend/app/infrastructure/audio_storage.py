import os
import uuid
from typing import Optional


class AudioStorage:
    def __init__(self, storage_path: str = "storage/audios"):
        self.storage_path = storage_path

    def save(
        self,
        file_content: bytes,
        file_ext: str,
        original_filename: Optional[str] = "",
    ) -> dict:
        # Ensure storage directory exists
        os.makedirs(self.storage_path, exist_ok=True)

        # Generate unique filename
        filename = f"{uuid.uuid4()}.{file_ext}"
        file_path = os.path.join(self.storage_path, filename)

        # Write file
        with open(file_path, "wb") as f:
            f.write(file_content)

        return {
            "file_path": file_path,
            "filename": filename,
            "file_ext": file_ext,
            "file_size": len(file_content),
        }

    def get_path(self, filename: str) -> str:
        return os.path.join(self.storage_path, filename)
