from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    CLASSIFIER_TYPE: str = "mock"
    DB_PATH: str = "pet_voice.db"
    AUDIO_STORAGE_PATH: str = "storage/audios"
    MAX_FILE_SIZE: int = 20 * 1024 * 1024  # 20MB
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    class Config:
        env_file = ".env"


settings = Settings()
