# Verification
- Exact published Kaggle archive locally downloaded; verified 36 CSV files, 31,000 rows × 19 numeric columns each, all finite.
- Validated notebook JSON and executed all 16 code cells sequentially in a fresh Python process against the real archive, capturing text, data frames and PNG figures. All cells passed.
- A real Jupyter kernel could not start in this sandbox because TCP and IPC socket binding were denied. Jupyter Restart and Run All is therefore not independently verified; run it locally.
- Streamlit AppTest passed for default state, changing recording to s35 and channel to ch19, last sample range, and empty selection warning. Browser rendering and different screen widths were not independently tested.
- Raw archive excluded from the delivered ZIP; download_data.py obtains it from Kaggle.
