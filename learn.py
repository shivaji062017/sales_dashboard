import argparse
import json
from pathlib import Path

import librosa
import numpy as np
import sounddevice as sd
import soundfile as sf


SAMPLE_RATE = 16000
CHANNELS = 1
RECORD_SECONDS = 4
DEFAULT_PROFILE = Path("voice_profile.json")


def record_audio(duration: int, sample_rate: int = SAMPLE_RATE) -> np.ndarray:
    print(f"Recording for {duration} seconds...")
    audio = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=CHANNELS,
        dtype="float32",
    )
    sd.wait()
    print("Recording complete.")
    return audio.flatten()


def save_wav(audio: np.ndarray, path: Path, sample_rate: int = SAMPLE_RATE) -> None:
    sf.write(path, audio, sample_rate)


def extract_voice_embedding(audio: np.ndarray, sample_rate: int = SAMPLE_RATE) -> np.ndarray:
    trimmed, _ = librosa.effects.trim(audio, top_db=20)
    if len(trimmed) < sample_rate:
        raise ValueError(
            "Audio is too short after trimming. Please speak more clearly.")

    mfcc = librosa.feature.mfcc(y=trimmed, sr=sample_rate, n_mfcc=20)
    delta = librosa.feature.delta(mfcc)
    delta2 = librosa.feature.delta(mfcc, order=2)

    features = np.vstack([mfcc, delta, delta2])
    mean_features = np.mean(features, axis=1)
    std_features = np.std(features, axis=1)
    embedding = np.concatenate([mean_features, std_features])
    return embedding.astype(np.float32)


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    denominator = np.linalg.norm(a) * np.linalg.norm(b)
    if denominator == 0:
        return 0.0
    return float(np.dot(a, b) / denominator)


def save_profile(embedding: np.ndarray, path: Path) -> None:
    payload = {"embedding": embedding.tolist()}
    path.write_text(json.dumps(payload, indent=2))


def load_profile(path: Path) -> np.ndarray:
    payload = json.loads(path.read_text())
    return np.array(payload["embedding"], dtype=np.float32)


def enroll(profile_path: Path, duration: int) -> None:
    print("Speak naturally during enrollment.")
    audio = record_audio(duration)
    save_wav(audio, Path("enrollment_sample.wav"))
    embedding = extract_voice_embedding(audio)
    save_profile(embedding, profile_path)
    print(f"Voice profile saved to {profile_path}")


def verify(profile_path: Path, duration: int, threshold: float) -> None:
    if not profile_path.exists():
        raise FileNotFoundError(
            f"Profile not found: {profile_path}. Run enroll first.")

    stored_embedding = load_profile(profile_path)
    print("Speak now for verification.")
    audio = record_audio(duration)
    save_wav(audio, Path("verification_sample.wav"))
    current_embedding = extract_voice_embedding(audio)

    score = cosine_similarity(stored_embedding, current_embedding)
    print(f"Similarity score: {score:.4f}")

    if score >= threshold:
        print("Match found: the voice is similar to the saved profile.")
    else:
        print("No match: the voice does not match the saved profile closely enough.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Simple personal voice recognition demo.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    enroll_parser = subparsers.add_parser(
        "enroll", help="Create a voice profile")
    enroll_parser.add_argument("--profile", type=Path, default=DEFAULT_PROFILE)
    enroll_parser.add_argument("--duration", type=int, default=RECORD_SECONDS)

    verify_parser = subparsers.add_parser(
        "verify", help="Verify against saved profile")
    verify_parser.add_argument("--profile", type=Path, default=DEFAULT_PROFILE)
    verify_parser.add_argument("--duration", type=int, default=RECORD_SECONDS)
    verify_parser.add_argument("--threshold", type=float, default=0.82)

    args = parser.parse_args()

    if args.command == "enroll":
        enroll(args.profile, args.duration)
    elif args.command == "verify":
        verify(args.profile, args.duration, args.threshold)


if __name__ == "__main__":
    main()
