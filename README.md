# EEG Data Analysis and Brain Signal Pattern Exploration

Learning project for the Data Analysis course. This package contains an evaluated notebook, Streamlit dashboard, summary CSVs, source code and a test. Review each finding and explain the code in your own words before using it in coursework.

## Data

[Aman Anand, Complete EEG Dataset (Kaggle), version 1](https://www.kaggle.com/datasets/amananandrai/complete-eeg-dataset). The listing credits [Zyma et al., EEG during mental arithmetic tasks](https://physionet.org/content/eegmat/1.0.0/). The Kaggle listing labels its license **Unknown**. Raw data is not bundled or intended for redistribution.

36 headerless files, 31,000 ordered rows per file, 19 measurements per row, 1,116,000 ordered observations (not independent subjects). CSV condition labels, sampling rate and units are not independently verified. Column positions are preserved as ch01–ch19; the advertised names are a lookup only. No classification or causal/clinical conclusions.

## Run on your computer

Install Python 3.11 or 3.12. Extract the project ZIP, open a terminal in this folder, and run:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python download_data.py
jupyter notebook notebooks/EEG_Analysis.ipynb
```

If the automatic download is blocked, download the **same dataset** from the Kaggle page and save its ZIP as `data/complete-eeg-dataset.zip`. Do not extract raw files into the published repository.

For the dashboard run:
```bash
streamlit run app.py
```
A local browser window opens. Select recording, channels and sample interval. The summary CSV can be downloaded from the last tab.

## Files
- `notebooks/EEG_Analysis.ipynb`: annotated notebook, nine questions and plots, findings and audit.
- `src/eeg.py`: shared validated loader, cleaner and feature extraction.
- `app.py`: Streamlit dashboard with cached loading and filters.
- `outputs/`: derived aggregate CSV tables (not raw waveforms).
- `test_app.py`: AppTest coverage for default and changed filters, last sample range and empty selection.
- `download_data.py`: fetches original data from Kaggle.

## Instructor checklist mapping
1–4: notebook title, imports, relative loader, data summary, missingness and unique values.
5–8: duplicate key check, IQR flags, signed values preserved, no unjustified fill or scaling, uniform names.
9–10: nine-question plan, PK/FK validation, 684-row recording/channel junction, RMS/IQR/SD/flat-run features. No model or PCA is necessary for the research questions.
11–14: plots for each question, all-channel histograms, numeric interpretation, conclusions, skewness and exported audit.
15–17: Markdown preceding code, shared functions, cached dashboard, dependencies and run instructions.

The app's layout uses stretch-width plots. Default/filter states tested programmatically; a visual check at multiple screen widths remains to be done on your device.
