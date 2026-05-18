from dataclasses import dataclass


@dataclass
class AudioInfo:
    sample_rate: int
    duration_seconds: float
    rms_energy: float
    zero_crossing_rate: float
    audio_quality: str
    energy_peak_count: int = 0
    spectral_centroid: float = 0.0
    pitch_fundamental: float = 0.0
    energy_variability: float = 0.0
