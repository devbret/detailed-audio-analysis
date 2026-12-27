import librosa
import numpy as np

from .config import HOP_LENGTH, NOTE_NAMES, TONNETZ_LABELS
from .labels import contrast_labels
from .serialize import events, matrix, series


def compute_beats(onset_env, sr, hop_length):
    tempo, beat_frames = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr, hop_length=hop_length, units="frames")
    beat_times = librosa.frames_to_time(beat_frames, sr=sr, hop_length=hop_length)
    bpm = 60.0 / np.diff(beat_times) if len(beat_times) > 1 else np.array([])
    return events(beat_times[:-1], bpm, 2), float(np.atleast_1d(tempo)[0])


def analyze_audio(file_path, hop_length=HOP_LENGTH):
    y, sr = librosa.load(file_path)

    onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop_length, aggregate=np.median)
    novelty = np.maximum(0, np.diff(onset_env))
    rms = librosa.feature.rms(y=y, hop_length=hop_length)[0]

    onset_frames = librosa.onset.onset_detect(y=y, sr=sr, hop_length=hop_length)
    onset_times = librosa.frames_to_time(onset_frames, sr=sr, hop_length=hop_length)

    mfccs = librosa.feature.mfcc(y=y, sr=sr, hop_length=hop_length)
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=hop_length)

    beats, overall_tempo = compute_beats(onset_env, sr, hop_length)

    centroid = librosa.feature.spectral_centroid(y=y, sr=sr, hop_length=hop_length)[0]
    bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr, hop_length=hop_length)[0]
    zcr = librosa.feature.zero_crossing_rate(y=y, hop_length=hop_length)[0]
    contrast = librosa.feature.spectral_contrast(y=y, sr=sr, hop_length=hop_length)
    rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr, hop_length=hop_length)[0]

    mel = librosa.feature.melspectrogram(y=y, sr=sr, hop_length=hop_length)
    mel_db = librosa.power_to_db(mel, ref=np.max)
    mel_hz = librosa.mel_frequencies(n_mels=mel.shape[0], fmin=0.0, fmax=sr / 2)

    tonnetz = librosa.feature.tonnetz(y=y, sr=sr, hop_length=hop_length)

    harmonic, percussive = librosa.effects.hpss(y)
    harm_energy = librosa.feature.rms(y=harmonic, hop_length=hop_length)[0]
    perc_energy = librosa.feature.rms(y=percussive, hop_length=hop_length)[0]
    harmonic_ratio = harm_energy / (harm_energy + perc_energy + 1e-8)

    S = np.abs(librosa.stft(y, hop_length=hop_length))
    flux = np.sqrt(np.sum(np.diff(S, axis=1) ** 2, axis=0))

    f0, _, _ = librosa.pyin(
        y,
        fmin=librosa.note_to_hz("C2"),
        fmax=librosa.note_to_hz("C7"),
        sr=sr,
        frame_length=2048,
        hop_length=hop_length,
    )

    centroid_delta = librosa.feature.delta(centroid)

    meta = {
        "sr": int(sr),
        "hop_length": hop_length,
        "duration": float(librosa.get_duration(y=y, sr=sr)),
        "frames": int(len(rms)),
        "overall_tempo": overall_tempo,
    }
    features = {
        "onsets": events(onset_times),
        "beats": beats,
        "onset_strength": series(onset_env, 3),
        "novelty": series(novelty, 3),
        "loudness": series(rms, 5),
        "timbre": matrix(mfccs, 2, labels=[str(i + 1) for i in range(len(mfccs))]),
        "chroma": matrix(chroma, 3, labels=NOTE_NAMES),
        "spectral_centroid": series(centroid, 1),
        "spectral_bandwidth": series(bandwidth, 1),
        "zero_crossing_rate": series(zcr, 4),
        "spectral_contrast": matrix(contrast, 2, labels=contrast_labels(sr), unit="Hz"),
        "spectral_rolloff": series(rolloff, 1),
        "mel_spectrogram": matrix(mel_db, 1, values=mel_hz, unit="Hz"),
        "tonnetz": matrix(tonnetz, 4, labels=TONNETZ_LABELS),
        "harmonics": series(harm_energy, 5),
        "percussives": series(perc_energy, 5),
        "harmonic_ratio": series(harmonic_ratio, 4),
        "spectral_flux": series(flux, 2),
        "pitch": series(f0, 2),
        "spectral_centroid_velocity": series(centroid_delta, 2),
    }
    return meta, features