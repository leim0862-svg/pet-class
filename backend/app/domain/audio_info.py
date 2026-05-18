from dataclasses import dataclass


@dataclass
class AudioInfo:
    sample_rate: int
    duration_seconds: float
    rms_energy: float
    zero_crossing_rate: float
    audio_quality: str
    energy_peak_count: int = 0
