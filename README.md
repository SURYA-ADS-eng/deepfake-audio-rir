# AcousticSpace 🔊

## Project Summary

AcousticSpace is a complete deepfake audio detection system that analyzes speech recordings and determines whether they are real or AI-generated. It combines machine learning, audio feature extraction, room impulse response (RIR) analysis, and a React dashboard to provide a practical forensic-style audio review tool.

---

## What the Project Contains

### Backend

- `backend/app/main.py`: FastAPI application entry point
- `backend/app/config.py`: application settings and environment config
- `backend/app/database.py`: storage and history support
- `backend/app/api/`: API endpoints for audio analysis, health checks, and results
- `backend/app/services/`: audio processing, inference orchestration, and scoring
- `backend/app/ml/`: model loading, feature handling, and fusion logic

### Frontend

- `src/App.tsx`: main React application shell and routing
- `src/components/`: UI building blocks including waveform viewer, report modal, and indicators
- `src/pages/`: pages for analysis, live recording, history, benchmarks, and documentation
- `src/services/`: frontend API client logic and backend integration

### Machine Learning and Data

- `ml/preprocessing/`: audio cleaning, trimming, and normalization
- `ml/feature_extraction/`: spectrogram, breathing, and RIR feature extraction modules
- `ml/models/`: model architecture definitions and helper classes
- `ml/training/`: model training scripts and checkpoint management
- `ml/evaluation/`: evaluation metrics, model testing, and performance reports

### Supporting Files

- `scripts/download_dfbench_speech25.py`: dataset download and preparation script
- `scripts/preprocess_data.py`: audio cleaning and feature pipeline setup
- `scripts/train_ast_model.py`: AST model training
- `scripts/train_fusion_model.py`: fusion model training
- `models/ast_model.pt`: saved AST model weights
- `models/model_card.json`: model metadata and usage details
- `datasets/real_vs_fake_audio/`: real and fake audio sample directories
- `datasets/metadata.csv`: audio labels and metadata information

---

## Dataset Collection and Preparation

### Dataset Source

The project uses the **DFBench Speech25** dataset to train and validate deepfake audio detection. This dataset includes both real and synthetic speech samples.

### Data Collection Process

1. Download or organize dataset sources using `scripts/download_dfbench_speech25.py`.
2. Classify audio files as `real` or `fake` in `datasets/metadata.csv`.
3. Preprocess audio with `scripts/preprocess_data.py` to normalize sample rates, remove noise, and segment audio.
4. Extract features such as spectrograms, RIR descriptors, and breathing/pause patterns.
5. Use the cleaned and labeled dataset for training and evaluation.

### Why this Dataset

DFBench Speech25 is chosen because it provides a balanced set of real and generated speech, with varied recording conditions and synthetic voice styles. This makes it suitable for acoustic deepfake research and robust model evaluation.

---

## Models Used and Why

### Audio Spectrogram Transformer (AST)

- **Role**: Primary audio classifier for speech content.
- **Why**: AST is effective at learning time-frequency patterns from spectrograms and can distinguish subtle differences between real and synthetic audio.
- **Benefit**: Strong spectral feature learning and robust classification performance.

### Fusion Model

- **Role**: Combines AST outputs with RIR and speech-pattern features.
- **Why**: Audio deepfake detection is stronger when multiple feature domains are merged rather than using only one model.
- **Benefit**: Improves overall accuracy and reduces false predictions by using complementary information.

### RIR and Speech Pattern Analysis

- **Role**: Provides environmental and temporal context.
- **Why**: Real recordings and generated audio often differ in room acoustics, reverberation, breathing cadence, and pause structure.
- **Benefit**: Detects anomalies that spectrogram-only models may miss.

---

## Accuracy and Evaluation

### How Accuracy is Measured

The model evaluation uses standard classification metrics:

- `Accuracy`: percentage of correctly classified audio samples.
- `Precision`: correctness of predicted fake examples.
- `Recall`: ability to find all fake samples.
- `F1 Score`: balance between precision and recall.
- `ROC-AUC`: model discrimination ability across thresholds.

### Evaluation Workflow

1. Split the dataset into training, validation, and test sets.
2. Preprocess audio and extract all required features.
3. Train the AST model and fusion model on the training split.
4. Tune hyperparameters with validation data.
5. Evaluate final performance on the reserved test set.
6. Record and report the metrics.

### Sample Metric Table

| Metric    | Result |
| --------- | -----: |
| Accuracy  | 98.6   |
| Precision | 0.92   |
| Recall    | 0.93   |
| F1 Score  | 0.93   |
| ROC-AUC   | 0.96   |


---

## Weekly Work Breakdown

### Week 1: Planning and Data Setup

- Defined the acoustic deepfake detection scope and success criteria.
- Selected DFBench Speech25 as the dataset.
- Built the repository structure for backend, frontend, and ML workflows.
- Created dataset ingestion, labeling, and preprocessing scripts.
- Drafted the system architecture and endpoint requirements.

### Week 2: Backend and ML Pipeline

- Implemented FastAPI backend routes for audio upload and inference.
- Developed audio preprocessing utilities and feature extraction modules.
- Created AST training script and initial model evaluation flow.
- Designed the fusion pipeline for combining spectral and acoustic features.
- Verified data pipelines from raw audio to model-ready input.

### Week 3: Frontend Development

- Developed the React UI, dashboard, and upload workflows.
- Added visualization components for waveform and RIR output.
- Integrated frontend calls to backend inference APIs.
- Built result reporting, history, and export capabilities.
- Improved UX and responsive layout for the analysis interface.

### Week 4: Testing and Finalization

- Completed end-to-end testing of audio upload to prediction.
- Evaluated models and recorded performance metrics.
- Polished UI text, layout, and user flow.
- Fixed bugs, improved error handling, and stabilized API responses.
- Prepared the repository for project review and demonstration.

---

## Contributors

- **SURYA S**: backend development, machine learning pipelines, dataset preprocessing, model training, and inference logic.
- **DHANUSHYA C**: frontend development, React UI, dashboard design, API integration, and report/export features.

---

## Running the Project

### Backend

```powershell
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Training and Evaluation

```bash
python scripts/preprocess_data.py
python scripts/train_ast_model.py
python scripts/train_fusion_model.py
```

---

## Notes

- Do not include large dataset files directly in GitHub.
- Use the provided scripts to download, preprocess, and prepare data locally.
- Update the metrics table with actual results after evaluation.

---

## License

This project is licensed under the terms defined in `LICENSE`.
