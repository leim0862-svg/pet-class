from typing import Optional

from sqlalchemy.orm import Session

from app.domain.entities import AudioRecord


class AudioRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, audio_record: AudioRecord) -> AudioRecord:
        self.db.add(audio_record)
        self.db.commit()
        self.db.refresh(audio_record)
        return audio_record

    def find_by_id(self, id: int) -> Optional[AudioRecord]:
        return self.db.query(AudioRecord).filter(AudioRecord.id == id).first()
