#!/usr/bin/env python3
"""Evaluate the trained classifier on the held-out test dataset."""
import glob
import os
import sys
import numpy as np
import soundfile as sf
import joblib
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix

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
        audio, sr = load_audio(file_path)
        features.append(compute_feature_vector(audio, sr))
        labels.append(0)

    for file_path in fake_files:
        audio, sr = load_audio(file_path)
        features.append(compute_feature_vector(audio, sr))
        labels.append(1)

    return np.stack(features), np.array(labels, dtype=np.int64)


def main():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f'Model not found at {MODEL_PATH}. Run train_real_classifier.py first.')

    pipeline = joblib.load(MODEL_PATH)
    X, y = build_dataset()

    y_pred = pipeline.predict(X)
    y_prob = pipeline.predict_proba(X)[:, 1]

    accuracy = accuracy_score(y, y_pred)
    precision = precision_score(y, y_pred, zero_division=0)
    recall = recall_score(y, y_pred, zero_division=0)
    f1 = f1_score(y, y_pred, zero_division=0)
    roc_auc = roc_auc_score(y, y_prob)
    cm = confusion_matrix(y, y_pred)

    print('Evaluated files:', len(y))
    print('Accuracy:', accuracy)
    print('Precision:', precision)
    print('Recall:', recall)
    print('F1 Score:', f1)
    print('ROC AUC:', roc_auc)
    print('Confusion Matrix:')
    print(cm)

    return {
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1_score': f1,
        'roc_auc': roc_auc,
        'confusion_matrix': cm.tolist(),
    }


if __name__ == '__main__':
    main()
