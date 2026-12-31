"""Download data from its publisher; do not redistribute the raw ZIP."""
from pathlib import Path
from urllib.request import urlretrieve
import zipfile
root=Path(__file__).resolve().parent
path=root/"data"/"complete-eeg-dataset.zip"
path.parent.mkdir(exist_ok=True)
if not path.exists():
    urlretrieve("https://www.kaggle.com/api/v1/datasets/download/amananandrai/complete-eeg-dataset",path)
with zipfile.ZipFile(path) as z:
    assert len([n for n in z.namelist() if n.lower().endswith(".csv")])==36
print("Dataset ready:",path)
