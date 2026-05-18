from sqlalchemy import Column, Integer, String, Float, Text, Boolean, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship

from app.database import Base


class Pet(Base):
    __tablename__ = "pets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(30), nullable=False)
    pet_type = Column(String(10), nullable=False)
    breed = Column(String(50), nullable=True)
    age = Column(String(20), nullable=True)
    gender = Column(String(10), nullable=True)
    personality_tags = Column(Text, nullable=True)  # JSON string
    common_behaviors = Column(Text, nullable=True)
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    audio_records = relationship("AudioRecord", back_populates="pet")
    analysis_results = relationship("AnalysisResult", back_populates="pet")


class AudioRecord(Base):
    __tablename__ = "audio_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    pet_id = Column(Integer, ForeignKey("pets.id"), nullable=True)
    file_path = Column(String, nullable=False)
    original_filename = Column(String, nullable=True)
    file_ext = Column(String(10), nullable=True)
    duration_seconds = Column(Float, nullable=True)
    sample_rate = Column(Integer, nullable=True)
    file_size = Column(Integer, nullable=True)
    audio_quality = Column(String(20), nullable=True)
    scene_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=func.now())

    pet = relationship("Pet", back_populates="audio_records")
    analysis_result = relationship("AnalysisResult", back_populates="audio_record", uselist=False)


class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    audio_record_id = Column(Integer, ForeignKey("audio_records.id"), nullable=False)
    pet_id = Column(Integer, ForeignKey("pets.id"), nullable=True)
    detected_species = Column(String(20), nullable=True)
    sound_type = Column(String(30), nullable=True)
    emotion = Column(String(30), nullable=True)
    intent = Column(String(30), nullable=True)
    confidence = Column(Float, nullable=True)
    audio_quality = Column(String(20), nullable=True)
    summary = Column(Text, nullable=True)
    possible_meanings = Column(Text, nullable=True)  # JSON
    suggestions = Column(Text, nullable=True)  # JSON
    risk_notice = Column(Text, nullable=True)
    raw_result = Column(Text, nullable=True)  # JSON
    created_at = Column(DateTime, default=func.now())

    audio_record = relationship("AudioRecord", back_populates="analysis_result")
    pet = relationship("Pet", back_populates="analysis_results")
    feedback = relationship("Feedback", back_populates="analysis_result", uselist=False)


class Feedback(Base):
    __tablename__ = "feedbacks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    analysis_result_id = Column(Integer, ForeignKey("analysis_results.id"), unique=True, nullable=False)
    feedback_type = Column(String(20), nullable=False)
    corrected_species = Column(String(20), nullable=True)
    corrected_sound_type = Column(String(30), nullable=True)
    corrected_intent = Column(String(30), nullable=True)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    analysis_result = relationship("AnalysisResult", back_populates="feedback")
