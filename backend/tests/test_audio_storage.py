import os

from app.infrastructure.audio_storage import AudioStorage


class TestAudioStorage:
    def test_save_creates_directory_and_file(self, audio_storage_dir):
        storage = AudioStorage(storage_path=audio_storage_dir)
        content = b"fake audio data"

        result = storage.save(content, "wav", "recording.wav")

        assert os.path.exists(result["file_path"])
        assert result["file_ext"] == "wav"
        assert result["file_size"] == len(content)
        assert result["filename"].endswith(".wav")

    def test_save_uses_uuid_filename(self, audio_storage_dir):
        storage = AudioStorage(storage_path=audio_storage_dir)
        content = b"data"

        result1 = storage.save(content, "mp3", "a.mp3")
        result2 = storage.save(content, "mp3", "b.mp3")

        # Each call should produce a unique filename
        assert result1["filename"] != result2["filename"]

    def test_save_file_content_is_correct(self, audio_storage_dir):
        storage = AudioStorage(storage_path=audio_storage_dir)
        content = b"hello world audio bytes"

        result = storage.save(content, "wav")
        with open(result["file_path"], "rb") as f:
            saved_content = f.read()
        assert saved_content == content

    def test_save_creates_directory_if_missing(self, tmp_path):
        nested_dir = str(tmp_path / "deep" / "nested" / "audios")
        storage = AudioStorage(storage_path=nested_dir)

        result = storage.save(b"data", "wav")
        assert os.path.exists(result["file_path"])

    def test_get_path(self, audio_storage_dir):
        storage = AudioStorage(storage_path=audio_storage_dir)

        path = storage.get_path("test.wav")
        assert path == os.path.join(audio_storage_dir, "test.wav")

    def test_default_storage_path(self):
        storage = AudioStorage()
        assert storage.storage_path == "storage/audios"
