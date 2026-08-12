#!/usr/bin/env python3
"""Evaluate the current AcousticSpace inference pipeline on labeled audio data."""
import glob
import os
import sys
import numpy as np
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BACKEND_APP_DIR = os.path.join(REPO_ROOT, 'backend', 'app')
if BACKEND_APP_DIR not in sys.path:
    sys.path.insert(0, BACKEND_APP_DIR)

from ml.inference import predictor


def load_audio(file_path: str):
    import soundfile as sf
    audio, sr = sf.read(file_path)
    if audio.ndim > 1:
        audio = np.mean(audio, axis=1)
    return audio, sr


def main():
    real_files = glob.glob(os.path.join('datasets', 'real_vs_fake_audio', 'real', '*.wav'))
    fake_files = glob.glob(os.path.join('datasets', 'real_vs_fake_audio', 'fake', '*.wav'))

    if not real_files and not fake_files:
        raise RuntimeError('No audio files found in datasets/real_vs_fake_audio')

    y_true = []
    y_prob = []
    y_pred = []

    file_count = 0
    for file_path in real_files:
        audio, sr = load_audio(file_path)
        result = predictor.predict(audio, sr)
        prob = float(result.get('deepfake_probability', 0.0)) / 100.0
        pred = 1 if prob > 0.5 else 0
        y_true.append(0)
        y_prob.append(prob)
        y_pred.append(pred)
        file_count += 1

    for file_path in fake_files:
        audio, sr = load_audio(file_path)
        result = predictor.predict(audio, sr)
        prob = float(result.get('deepfake_probability', 0.0)) / 100.0
        pred = 1 if prob > 0.5 else 0
        y_true.append(1)
        y_prob.append(prob)
        y_pred.append(pred)
        file_count += 1

    if file_count == 0:
        raise RuntimeError('No audio files evaluated.')

    accuracy = accuracy_score(y_true, y_pred)
    precision = precision_score(y_true, y_pred, zero_division=0)
    recall = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    try:
        roc_auc = roc_auc_score(y_true, y_prob)
    except ValueError:
        roc_auc = float('nan')
    cm = confusion_matrix(y_true, y_pred)

    print('Evaluated files:', file_count)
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
