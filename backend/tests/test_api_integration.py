import io
import math
import os
import struct
import wave
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, StaticPool
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app


@pytest.fixture(autouse=True)
def setup_db(tmp_path):
    """Create a fresh DB for each test and override get_db."""
    # Use StaticPool to share the same connection across threads
    # This is necessary for SQLite :memory: databases with TestClient
    # which runs endpoints in worker threads
    test_engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=test_engine)
    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    def override_get_db():
        session = TestSession()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db

    # Patch audio storage path
    import app.config as config_mod
    original = config_mod.settings.AUDIO_STORAGE_PATH
    config_mod.settings.AUDIO_STORAGE_PATH = str(tmp_path / "audios")

    yield

    app.dependency_overrides.clear()
    config_mod.settings.AUDIO_STORAGE_PATH = original


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def _create_wav_file(duration_seconds: float = 2.0, sample_rate: int = 16000) -> bytes:
    """Create a minimal WAV file in memory."""
    n_samples = int(sample_rate * duration_seconds)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = b""
        for i in range(n_samples):
            value = int(16000 * math.sin(2 * math.pi * 440 * i / sample_rate))
            frames += struct.pack("<h", value)
        wf.writeframes(frames)
    buf.seek(0)
    return buf.read()


# ========== Health Check ==========


class TestHealthCheck:
    def test_health(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}


# ========== Pet API ==========


class TestPetAPI:
    def test_create_pet(self, client):
        resp = client.post(
            "/api/v1/pets",
            json={
                "name": "小黑",
                "pet_type": "dog",
                "breed": "拉布拉多",
                "age": "3岁",
                "gender": "male",
                "personality_tags": ["活泼", "友好"],
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "小黑"
        assert data["pet_type"] == "dog"
        assert data["breed"] == "拉布拉多"
        assert data["personality_tags"] == ["活泼", "友好"]
        assert data["id"] is not None

    def test_list_pets_empty(self, client):
        resp = client.get("/api/v1/pets")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_pets(self, client):
        client.post("/api/v1/pets", json={"name": "旺财", "pet_type": "dog"})
        client.post("/api/v1/pets", json={"name": "咪咪", "pet_type": "cat"})
        resp = client.get("/api/v1/pets")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 2

    def test_get_pet(self, client):
        resp = client.post("/api/v1/pets", json={"name": "旺财", "pet_type": "dog"})
        pet_id = resp.json()["id"]
        resp = client.get(f"/api/v1/pets/{pet_id}")
        assert resp.status_code == 200
        assert resp.json()["name"] == "旺财"

    def test_get_pet_not_found(self, client):
        resp = client.get("/api/v1/pets/999")
        assert resp.status_code == 404

    def test_update_pet(self, client):
        resp = client.post("/api/v1/pets", json={"name": "旺财", "pet_type": "dog"})
        pet_id = resp.json()["id"]
        resp = client.put(
            f"/api/v1/pets/{pet_id}", json={"name": "旺财2", "age": "5岁"}
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "旺财2"
        assert data["age"] == "5岁"

    def test_update_pet_not_found(self, client):
        resp = client.put("/api/v1/pets/999", json={"name": "x"})
        assert resp.status_code == 404

    def test_delete_pet(self, client):
        resp = client.post("/api/v1/pets", json={"name": "旺财", "pet_type": "dog"})
        pet_id = resp.json()["id"]
        resp = client.delete(f"/api/v1/pets/{pet_id}")
        assert resp.status_code == 204
        resp = client.get(f"/api/v1/pets/{pet_id}")
        assert resp.status_code == 404

    def test_delete_pet_not_found(self, client):
        resp = client.delete("/api/v1/pets/999")
        assert resp.status_code == 404


# ========== Analysis API ==========


class TestAnalysisAPI:
    def test_analyze_without_pet(self, client):
        wav_bytes = _create_wav_file(duration_seconds=2.0)
        resp = client.post(
            "/api/v1/analyze",
            files={"file": ("test.wav", io.BytesIO(wav_bytes), "audio/wav")},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "analysis_id" in data
        assert "audio_record_id" in data
        assert "detected_species" in data
        assert "sound_type" in data
        assert "emotion" in data
        assert "intent" in data
        assert "confidence" in data
        assert "summary" in data
        assert "possible_meanings" in data
        assert "suggestions" in data
        assert "risk_notice" in data

    def test_analyze_with_pet_type_hint(self, client):
        wav_bytes = _create_wav_file(duration_seconds=2.0)
        resp = client.post(
            "/api/v1/analyze",
            files={"file": ("test.wav", io.BytesIO(wav_bytes), "audio/wav")},
            data={"pet_type_hint": "dog"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["detected_species"] == "dog"
        assert data["detected_species_label"] == "狗"
        assert data["confidence_text"] is not None

    def test_analyze_with_pet_id(self, client):
        # Create a pet first
        pet_resp = client.post(
            "/api/v1/pets", json={"name": "旺财", "pet_type": "dog"}
        )
        pet_id = pet_resp.json()["id"]

        wav_bytes = _create_wav_file(duration_seconds=2.0)
        resp = client.post(
            "/api/v1/analyze",
            files={"file": ("test.wav", io.BytesIO(wav_bytes), "audio/wav")},
            data={"pet_id": str(pet_id)},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["detected_species"] == "dog"

    def test_analyze_with_scene_text(self, client):
        wav_bytes = _create_wav_file(duration_seconds=2.0)
        resp = client.post(
            "/api/v1/analyze",
            files={"file": ("test.wav", io.BytesIO(wav_bytes), "audio/wav")},
            data={"pet_type_hint": "cat", "scene_text": "猫在食盆旁边叫"},
        )
        assert resp.status_code == 200

    def test_analyze_unsupported_format(self, client):
        resp = client.post(
            "/api/v1/analyze",
            files={"file": ("test.txt", io.BytesIO(b"hello"), "text/plain")},
        )
        assert resp.status_code == 400
        assert "不支持" in resp.json()["detail"]

    def test_analyze_pet_not_found(self, client):
        wav_bytes = _create_wav_file(duration_seconds=2.0)
        resp = client.post(
            "/api/v1/analyze",
            files={"file": ("test.wav", io.BytesIO(wav_bytes), "audio/wav")},
            data={"pet_id": "999"},
        )
        assert resp.status_code == 404


# ========== Feedback API ==========


class TestFeedbackAPI:
    def _create_analysis(self, client):
        wav_bytes = _create_wav_file(duration_seconds=2.0)
        resp = client.post(
            "/api/v1/analyze",
            files={"file": ("test.wav", io.BytesIO(wav_bytes), "audio/wav")},
            data={"pet_type_hint": "dog"},
        )
        return resp.json()["analysis_id"]

    def test_submit_feedback(self, client):
        analysis_id = self._create_analysis(client)
        resp = client.post(
            "/api/v1/feedbacks",
            json={
                "analysis_result_id": analysis_id,
                "feedback_type": "accurate",
                "comment": "看起来很准确",
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] is not None
        assert data["message"] == "反馈已记录"

    def test_submit_feedback_update(self, client):
        analysis_id = self._create_analysis(client)
        # First feedback
        client.post(
            "/api/v1/feedbacks",
            json={
                "analysis_result_id": analysis_id,
                "feedback_type": "accurate",
            },
        )
        # Update feedback
        resp = client.post(
            "/api/v1/feedbacks",
            json={
                "analysis_result_id": analysis_id,
                "feedback_type": "inaccurate",
                "comment": "不对，应该是想吃东西",
            },
        )
        assert resp.status_code == 200
        assert resp.json()["message"] == "反馈已更新"

    def test_submit_feedback_analysis_not_found(self, client):
        resp = client.post(
            "/api/v1/feedbacks",
            json={
                "analysis_result_id": 999,
                "feedback_type": "accurate",
            },
        )
        assert resp.status_code == 404


# ========== History API ==========


class TestHistoryAPI:
    def _create_analysis(self, client, pet_type_hint="dog"):
        wav_bytes = _create_wav_file(duration_seconds=2.0)
        resp = client.post(
            "/api/v1/analyze",
            files={"file": ("test.wav", io.BytesIO(wav_bytes), "audio/wav")},
            data={"pet_type_hint": pet_type_hint},
        )
        return resp.json()

    def test_list_history_empty(self, client):
        resp = client.get("/api/v1/history")
        assert resp.status_code == 200
        data = resp.json()
        assert data["items"] == []
        assert data["total"] == 0

    def test_list_history(self, client):
        self._create_analysis(client)
        self._create_analysis(client, "cat")
        resp = client.get("/api/v1/history")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 2
        assert len(data["items"]) == 2
        item = data["items"][0]
        assert "analysis_id" in item
        assert "detected_species_label" in item
        assert "sound_type_label" in item
        assert "intent_label" in item
        assert "confidence" in item
        assert "has_feedback" in item

    def test_list_history_with_pagination(self, client):
        for _ in range(3):
            self._create_analysis(client)
        resp = client.get("/api/v1/history?limit=2&offset=0")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 3
        assert len(data["items"]) == 2
        assert data["limit"] == 2
        assert data["offset"] == 0

    def test_list_history_with_pet_filter(self, client):
        # Create pet and analysis with pet_id
        pet_resp = client.post(
            "/api/v1/pets", json={"name": "旺财", "pet_type": "dog"}
        )
        pet_id = pet_resp.json()["id"]

        wav_bytes = _create_wav_file(duration_seconds=2.0)
        client.post(
            "/api/v1/analyze",
            files={"file": ("test.wav", io.BytesIO(wav_bytes), "audio/wav")},
            data={"pet_id": str(pet_id)},
        )
        # Also create one without pet_id
        self._create_analysis(client, "cat")

        resp = client.get(f"/api/v1/history?pet_id={pet_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 1

    def test_get_history_detail(self, client):
        analysis = self._create_analysis(client)
        analysis_id = analysis["analysis_id"]
        resp = client.get(f"/api/v1/history/{analysis_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["analysis_id"] == analysis_id
        assert "detected_species" in data
        assert "detected_species_label" in data
        assert "sound_type_label" in data
        assert "emotion_label" in data
        assert "intent_label" in data
        assert "summary" in data
        assert "possible_meanings" in data
        assert "suggestions" in data
        assert "risk_notice" in data
        assert "sample_rate" in data
        assert "duration_seconds" in data

    def test_get_history_detail_not_found(self, client):
        resp = client.get("/api/v1/history/999")
        assert resp.status_code == 404

    def test_history_with_feedback(self, client):
        analysis = self._create_analysis(client)
        analysis_id = analysis["analysis_id"]
        # Submit feedback
        client.post(
            "/api/v1/feedbacks",
            json={
                "analysis_result_id": analysis_id,
                "feedback_type": "inaccurate",
                "corrected_intent": "hungry",
                "comment": "应该是饿了",
            },
        )
        # Check history detail
        resp = client.get(f"/api/v1/history/{analysis_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["feedback_type"] == "inaccurate"
        assert data["corrected_intent"] == "hungry"
        assert data["feedback_comment"] == "应该是饿了"

        # Check history list has_feedback
        resp = client.get("/api/v1/history")
        assert resp.status_code == 200
        items = resp.json()["items"]
        found = [i for i in items if i["analysis_id"] == analysis_id]
        assert len(found) == 1
        assert found[0]["has_feedback"] is True


# ========== Audio API ==========


class TestAudioAPI:
    def test_get_audio(self, client):
        wav_bytes = _create_wav_file(duration_seconds=2.0)
        resp = client.post(
            "/api/v1/analyze",
            files={"file": ("test.wav", io.BytesIO(wav_bytes), "audio/wav")},
            data={"pet_type_hint": "dog"},
        )
        audio_record_id = resp.json()["audio_record_id"]

        resp = client.get(f"/api/v1/audios/{audio_record_id}")
        assert resp.status_code == 200
        assert resp.headers["content-type"] == "audio/wav"

    def test_get_audio_not_found(self, client):
        resp = client.get("/api/v1/audios/999")
        assert resp.status_code == 404
