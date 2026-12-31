"""Descriptive analysis of the exact Kaggle Complete EEG Dataset (version 1)."""
from pathlib import Path
import zipfile
import numpy as np
import pandas as pd

CHANNELS = [f"ch{i:02}" for i in range(1,20)]
LISTED_CHANNELS = "Fp1 Fp2 F3 F4 F7 F8 T3 T4 C3 C4 T5 T6 P3 P4 O1 O2 Fz Cz Pz".split()
FILES = [f"s{i:02}.csv" for i in range(36)]
WINDOW = 500  # samples, not seconds
SOURCE = "https://www.kaggle.com/datasets/amananandrai/complete-eeg-dataset"
def load(path):
    """Read ordered headerless files; reject incompatible shapes and missing/nonfinite values."""
    frames=[]
    with zipfile.ZipFile(path) as z:
        names=sorted(n for n in z.namelist() if n.lower().endswith(".csv"))
        if [Path(n).name for n in names] != FILES:
            raise ValueError("Expected s00.csv to s35.csv from Complete EEG Dataset version 1.")
        for n in names:
            with z.open(n) as f:
                x=pd.read_csv(f, header=None, dtype="float32")
            if x.shape != (31000,19):
                raise ValueError(f"{n}: expected 31,000 rows and 19 columns, got {x.shape}")
            x.columns=CHANNELS
            x.insert(0,"sample_index",np.arange(len(x),dtype="int32"))
            x.insert(0,"recording_id",Path(n).stem)
            frames.append(x)
    df=pd.concat(frames,ignore_index=True)
    df["recording_id"]=df["recording_id"].astype("category")
    return df

def clean(df_raw):
    """Preserve signed samples and repeats; drop only duplicate observation keys."""
    df=df_raw.copy()
    # Coerce any nonnumeric values, treat infinity as missing, and fail clearly rather than invent EEG.
    df[CHANNELS]=df[CHANNELS].replace([np.inf,-np.inf],np.nan)
    before=df[CHANNELS].isna().sum()
    df=df.drop_duplicates(subset=["recording_id","sample_index"])
    if before.sum():
        raise ValueError("Unexpected missing EEG values; review original data before proceeding.")
    assert not df.duplicated(["recording_id","sample_index"]).any()
    return df,before

def longest_run(x):
    boundaries=np.r_[0,np.flatnonzero(x[1:]!=x[:-1])+1,len(x)]
    return int(np.diff(boundaries).max())

def summarize(df,before):
    """Construct recording, channel and junction tables plus an audit and window features."""
    recs=[]; pairs=[]; windows=[]; corrs={}
    for rid,g in df.groupby("recording_id",observed=True):
        x=g[CHANNELS]
        recs.append({"recording_id":str(rid),"samples":len(g),
                     "rms":float(np.sqrt(np.mean(x.astype("float64").to_numpy()**2))),
                     "mean_channel_sd":float(x.std().mean())})
        q1=x.quantile(.25); q3=x.quantile(.75); iqr=q3-q1
        flags=(x.lt(q1-1.5*iqr)|x.gt(q3+1.5*iqr)).mean()*100
        for c in CHANNELS:
            v=x[c].to_numpy(dtype="float64")
            pairs.append({"recording_id":str(rid),"channel_id":c,"mean":v.mean(),"median":np.median(v),
                          "std":v.std(ddof=1),"iqr":iqr[c],"iqr_flag_pct":flags[c],
                          "max_equal_run":longest_run(v),"missing":int(x[c].isna().sum())})
        # Only complete nonoverlapping fixed-length windows.
        a=x.to_numpy(dtype="float64"); k=len(a)//WINDOW
        rms=np.sqrt(np.mean(a[:k*WINDOW].reshape(k,WINDOW,19)**2,axis=1))
        for i,v in enumerate(rms):
            windows.append({"recording_id":str(rid),"sample_start":i*WINDOW,**dict(zip(CHANNELS,v))})
        corrs[str(rid)]=x.corr()
    recordings=pd.DataFrame(recs)
    channels=pd.DataFrame({"channel_id":CHANNELS,"listed_name":LISTED_CHANNELS})
    junction=pd.DataFrame(pairs); win=pd.DataFrame(windows)
    assert recordings.recording_id.is_unique and channels.channel_id.is_unique
    assert not junction.duplicated(["recording_id","channel_id"]).any()
    assert junction.recording_id.isin(recordings.recording_id).all() and junction.channel_id.isin(channels.channel_id).all()
    assert len(junction.merge(recordings,on="recording_id",validate="many_to_one").merge(channels,on="channel_id",validate="many_to_one"))==len(junction)==684
    x=df[CHANNELS]
    audit=pd.DataFrame({"variable":CHANNELS,"dtype":x.dtypes.astype(str).values,
        "missing_before":before.values,"missing_after":x.isna().sum().values,
        "unique_values":x.nunique().values,"skewness":x.skew().values,
        "mean":x.mean().values,"median":x.median().values,"std":x.std().values,
        "min":x.min().values,"max":x.max().values})
    audit["verdict"]=np.select([audit.skewness>.5,audit.skewness<-.5],["right-skewed","left-skewed"],default="approximately symmetric")
    audit["treatment"]="Keep signed values; robust IQR summaries, no imputation or clipping"
    return recordings,channels,junction,win,corrs,audit
