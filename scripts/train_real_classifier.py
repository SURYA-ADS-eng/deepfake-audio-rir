#!/usr/bin/env python3
"""Train a real deepfake audio classifier using available labeled audio data."""
import glob
import os
import sys
import numpy as np
import soundfile as sf
import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from ml.feature_extraction.rir_features import extract_rir_features
from ml.feature_extraction.breathing_features import extract_breathing_features

MODEL_PATH = os.path.join(REPO_ROOT, 'models', 'audio_classifier.joblib')
DATA_ROOT = os.path.join(REPO_ROOT, 'datasets', 'real_vs_fake_audio')


def load_audio(file_path: str):
    audio, sr = sf.read(file_path)
    if audio.ndim > 1:
        audio = np.mean(audio, axis=1)
    return audio.astype(np.float32), sr


def compute_feature_vector(audio_data: np.ndarray, sample_rate: int = 22050):
    if len(audio_data) == 0:
        return np.zeros(12, dtype=np.float32)

    energy = np.abs(audio_data)
    zcr = np.mean(np.diff(np.sign(audio_data)) != 0)
    duration = len(audio_data) / sample_rate
    mean_energy = float(np.mean(energy))
    std_energy = float(np.std(audio_data))
    max_energy = float(np.max(energy))
    min_energy = float(np.min(energy))

    rir = extract_rir_features(audio_data, sample_rate)
    breath = extract_breathing_features(audio_data, sample_rate)

    return np.array([
        duration,
        mean_energy,
        std_energy,
        max_energy,
        min_energy,
        zcr,
        rir.get('rt60_seconds', 0.0),
        rir.get('reflection_mismatch_score', 0.0),
        rir.get('clarity_c50_db', 0.0),
        breath.get('breath_spans_count', 0),
        breath.get('respiration_rate_bpm', 0.0),
        breath.get('pause_to_speech_ratio', 0.0),
    ], dtype=np.float32)


def build_dataset():
    real_files = sorted(glob.glob(os.path.join(DATA_ROOT, 'real', '*.wav')))
    fake_files = sorted(glob.glob(os.path.join(DATA_ROOT, 'fake', '*.wav')))

    features = []
    labels = []

    for file_path in real_files:
        try:
            audio, sr = load_audio(file_path)
            features.append(compute_feature_vector(audio, sr))
            labels.append(0)
        except Exception:
            continue

    for file_path in fake_files:
        try:
            audio, sr = load_audio(file_path)
            features.append(compute_feature_vector(audio, sr))
            labels.append(1)
        except Exception:
            continue

    return np.stack(features), np.array(labels, dtype=np.int64)


def main():
    X, y = build_dataset()
    if len(X) == 0:
        raise RuntimeError('No audio features were extracted from the dataset.')

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    pipeline = Pipeline([
        ('scaler', StandardScaler()),
        ('classifier', LogisticRegression(max_iter=1000, class_weight='balanced', random_state=42))
    ])
    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]

    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, zero_division=0)
    recall = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    roc_auc = roc_auc_score(y_test, y_prob)

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)

    print('Trained classifier saved to:', MODEL_PATH)
    print('Test samples:', len(y_test))
    print('Accuracy:', accuracy)
    print('Precision:', precision)
    print('Recall:', recall)
    print('F1 Score:', f1)
    print('ROC AUC:', roc_auc)

    return {
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1_score': f1,
        'roc_auc': roc_auc,
    }


if __name__ == '__main__':
    main()
