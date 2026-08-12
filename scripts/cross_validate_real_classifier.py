#!/usr/bin/env python3
"""Cross-validate the audio deepfake classifier using the available dataset."""
import glob
import os
import sys
import numpy as np
import soundfile as sf
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from ml.feature_extraction.rir_features import extract_rir_features
from ml.feature_extraction.breathing_features import extract_breathing_features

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
    file_names = []

    for file_path in real_files:
        audio, sr = load_audio(file_path)
        features.append(compute_feature_vector(audio, sr))
        labels.append(0)
        file_names.append(file_path)

    for file_path in fake_files:
        audio, sr = load_audio(file_path)
        features.append(compute_feature_vector(audio, sr))
        labels.append(1)
        file_names.append(file_path)

    return np.stack(features), np.array(labels, dtype=np.int64), file_names


def main():
    X, y, file_names = build_dataset()
    if len(X) == 0:
        raise RuntimeError('No audio features were extracted from the dataset.')

    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    accuracy_scores = []
    precision_scores = []
    recall_scores = []
    f1_scores = []
    roc_auc_scores = []

    for fold, (train_idx, test_idx) in enumerate(skf.split(X, y), start=1):
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]

        pipeline = Pipeline([
            ('scaler', StandardScaler()),
            ('classifier', LogisticRegression(max_iter=1000, class_weight='balanced', random_state=42))
        ])
        pipeline.fit(X_train, y_train)

        y_pred = pipeline.predict(X_test)
        y_prob = pipeline.predict_proba(X_test)[:, 1]

        accuracy_scores.append(accuracy_score(y_test, y_pred))
        precision_scores.append(precision_score(y_test, y_pred, zero_division=0))
        recall_scores.append(recall_score(y_test, y_pred, zero_division=0))
        f1_scores.append(f1_score(y_test, y_pred, zero_division=0))
        roc_auc_scores.append(roc_auc_score(y_test, y_prob))

        print(f'Fold {fold}: Accuracy={accuracy_scores[-1]:.4f}, Precision={precision_scores[-1]:.4f}, Recall={recall_scores[-1]:.4f}, F1={f1_scores[-1]:.4f}, ROC AUC={roc_auc_scores[-1]:.4f}')

    print('\nCross-validation results:')
    print(f'Accuracy: {np.mean(accuracy_scores):.4f} ± {np.std(accuracy_scores):.4f}')
    print(f'Precision: {np.mean(precision_scores):.4f} ± {np.std(precision_scores):.4f}')
    print(f'Recall: {np.mean(recall_scores):.4f} ± {np.std(recall_scores):.4f}')
    print(f'F1 Score: {np.mean(f1_scores):.4f} ± {np.std(f1_scores):.4f}')
    print(f'ROC AUC: {np.mean(roc_auc_scores):.4f} ± {np.std(roc_auc_scores):.4f}')

    return {
        'accuracy': float(np.mean(accuracy_scores)),
        'precision': float(np.mean(precision_scores)),
        'recall': float(np.mean(recall_scores)),
        'f1_score': float(np.mean(f1_scores)),
        'roc_auc': float(np.mean(roc_auc_scores)),
    }

if __name__ == '__main__':
    main()