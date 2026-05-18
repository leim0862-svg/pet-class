import numpy as np

from app.domain.audio_info import AudioInfo


class AudioPreprocessor:
    def inspect(self, audio_path: str) -> AudioInfo:
        import librosa

        y, sr = librosa.load(audio_path, sr=16000, mono=True)

        duration_seconds = float(len(y) / sr)

        rms_energy = float(np.sqrt(np.mean(y ** 2)))

        zero_crossing_rate = float(np.mean(np.abs(np.diff(np.sign(y))) > 0))

        # Estimate energy peak count from amplitude changes
        amplitude = np.abs(y)
        threshold = np.max(amplitude) * 0.5
        above = amplitude > threshold
        transitions = np.diff(above.astype(int))
        energy_peak_count = int(np.sum(transitions == 1))

        # Determine audio quality
        if duration_seconds < 1:
            audio_quality = "too_short"
        elif duration_seconds > 30:
            audio_quality = "too_long"
        elif rms_energy < 0.005:
            audio_quality = "too_quiet"
        else:
            audio_quality = "good"

        return AudioInfo(
            sample_rate=sr,
            duration_seconds=duration_seconds,
            rms_energy=rms_energy,
            zero_crossing_rate=zero_crossing_rate,
            audio_quality=audio_quality,
            energy_peak_count=energy_peak_count,
        )
