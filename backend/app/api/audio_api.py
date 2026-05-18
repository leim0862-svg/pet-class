import os

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.audio_repository import AudioRepository

router = APIRouter(prefix="/api/v1/audios", tags=["audio"])


@router.get("/{audio_record_id}")
def get_audio(audio_record_id: int, db: Session = Depends(get_db)):
    repo = AudioRepository(db)
    audio_record = repo.find_by_id(audio_record_id)
    if audio_record is None:
        raise HTTPException(status_code=404, detail=f"音频记录不存在(id={audio_record_id})")

    file_path = audio_record.file_path
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="音频文件不存在")

    # Determine media type based on extension
    media_types = {
        "wav": "audio/wav",
        "mp3": "audio/mpeg",
        "m4a": "audio/mp4",
        "webm": "audio/webm",
        "ogg": "audio/ogg",
    }
    ext = audio_record.file_ext or ""
    media_type = media_types.get(ext.lower(), "application/octet-stream")

    filename = audio_record.original_filename or os.path.basename(file_path)

    return FileResponse(
        path=file_path,
        media_type=media_type,
        filename=filename,
    )
