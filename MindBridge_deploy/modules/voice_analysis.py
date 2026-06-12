import librosa
import numpy as np
import os
import base64
from IPython.display import display, Javascript
from google.colab.output import eval_js

emotion_scores = {
    "happy": 9.0,
    "surprise": 7.0,
    "neutral": 6.0,
    "fear": 3.5,
    "sad": 2.5,
    "angry": 2.0,
    "disgust": 2.0
}

def extract_audio_features(audio_path):
    try:
        y, sr = librosa.load(audio_path, sr=22050, mono=True)
    except Exception:
        os.system(f"ffmpeg -i {audio_path} /content/audio.wav -y -loglevel quiet")
        y, sr = librosa.load("/content/audio.wav", sr=22050, mono=True)

    rms = librosa.feature.rms(y=y)[0]
    avg_energy = float(np.mean(rms))

    pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
    pitch_values = pitches[magnitudes > np.median(magnitudes)]
    avg_pitch = float(np.mean(pitch_values)) if len(pitch_values) > 0 else 0

    zcr = librosa.feature.zero_crossing_rate(y)[0]
    avg_zcr = float(np.mean(zcr))

    mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
    avg_mfcc = float(np.mean(mfccs[0]))

    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
    tempo = float(tempo) if hasattr(tempo, "__float__") else float(tempo[0])

    return {
        "energy": round(avg_energy, 4),
        "pitch": round(avg_pitch, 2),
        "speech_rate": round(avg_zcr, 4),
        "mfcc": round(avg_mfcc, 2),
        "tempo": round(tempo, 2)
    }

def score_voice_wellness(features):
    score = 5.0
    if features["energy"] < 0.01:
        score -= 2.0
    elif features["energy"] > 0.05:
        score += 2.0
    else:
        score += features["energy"] * 40
    if features["pitch"] > 150:
        score += 1.5
    elif features["pitch"] < 80 and features["pitch"] > 0:
        score -= 1.5
    if features["speech_rate"] < 0.05:
        score -= 1.0
    elif features["speech_rate"] > 0.1:
        score += 1.0
    return round(max(1.0, min(10.0, score)), 1)

def get_voice_label(score):
    if score >= 8:
        return "High Energy & Positive"
    elif score >= 6:
        return "Moderate Energy"
    elif score >= 4:
        return "Low Energy"
    else:
        return "Very Low Energy / Distressed"

def analyze_voice(audio_path=None):
    print("\n🎤 Analyzing voice tone and energy...\n")
    if audio_path is None:
        print("No audio path provided.")
        return None
    features = extract_audio_features(audio_path)
    score = score_voice_wellness(features)
    label = get_voice_label(score)
    print(f"Energy Level  : {features['energy']}")
    print(f"Avg Pitch     : {features['pitch']} Hz")
    print(f"Speech Rate   : {features['speech_rate']}")
    print(f"Tempo         : {features['tempo']} BPM")
    print(f"\n💚 Voice Score  : {score}/10")
    print(f"🏷️  Voice Label  : {label}")
    return {
        "features": features,
        "wellness_score": score,
        "label": label
    }
