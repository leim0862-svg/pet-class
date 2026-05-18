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

        # Spectral centroid (brightness indicator)
        spectral_centroid = 0.0
        try:
            sc = librosa.feature.spectral_centroid(y=y, sr=sr)
            spectral_centroid = float(np.mean(sc))
        except Exception:
            pass

        # Fundamental pitch estimation
        pitch_fundamental = 0.0
        try:
            f0, voiced_flag, _ = librosa.pyin(
                y, fmin=50, fmax=2000, sr=sr
            )
            voiced_f0 = f0[voiced_flag] if voiced_flag is not None and len(voiced_flag) > 0 else None
            if voiced_f0 is not None and len(voiced_f0) > 0:
                pitch_fundamental = float(np.nanmedian(voiced_f0))
        except Exception:
            pass

        # Energy variability (how bursty the sound is)
        energy_variability = 0.0
        if duration_seconds > 0:
            frame_length = int(sr * 0.1)
            if frame_length > 0 and len(y) >= frame_length:
                rms_frames = librosa.feature.rms(y=y, frame_length=frame_length)[0]
                if len(rms_frames) > 1:
                    energy_variability = float(np.std(rms_frames) / (np.mean(rms_frames) + 1e-6))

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
            spectral_centroid=spectral_centroid,
            pitch_fundamental=pitch_fundamental,
            energy_variability=energy_variability,
        )
