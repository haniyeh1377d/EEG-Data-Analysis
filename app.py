import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from src.eeg import CHANNELS,load,clean,summarize

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title="EEG Signal Explorer",layout="wide")
st.title("EEG Signal Explorer")
st.caption("Descriptive exploration of 36 recordings • no condition labels • axes are sample indices")
@st.cache_data(show_spinner="Reading and validating recordings...")
def get_data(filename,modified):
    df,_=clean(load(filename))
    return df
@st.cache_data(show_spinner="Computing summary features...")
def get_summary(filename,modified):
    df=get_data(filename,modified)
    return summarize(df,df[CHANNELS].isna().sum())
path=ROOT/"data"/"complete-eeg-dataset.zip"
if not path.exists():
    st.info("Run python download_data.py in the project folder, then refresh this page.")
    st.stop()
try:
    df=get_data(str(path),path.stat().st_mtime)
    recs,channels,junction,win,corrs,audit=get_summary(str(path),path.stat().st_mtime)
except (ValueError,OSError) as exc:
    st.error(f"Cannot load the dataset: {exc}")
    st.stop()
st.sidebar.header("Filters")
rid=st.sidebar.selectbox("Recording",recs.recording_id.tolist())
cs=st.sidebar.multiselect("Channels",CHANNELS,default=CHANNELS[:3])
if not cs:
    st.warning("Choose at least one channel.");st.stop()
start=st.sidebar.slider("First sample",0,30000,0,500)
length=st.sidebar.slider("Number of samples",100,1000,500,100)
g=df.loc[df.recording_id==rid]
j=junction.loc[(junction.recording_id==rid)&junction.channel_id.isin(cs)]
a,b,c=st.columns(3)
a.metric("Recordings",len(recs));b.metric("Ordered rows",f"{len(df):,}");c.metric("Channels",len(CHANNELS))
tabs=st.tabs(["Signal","Quality & distribution","Relationships","Recording summary"])
with tabs[0]:
    wave=g.iloc[start:start+length]
    st.plotly_chart(px.line(wave,x="sample_index",y=cs,labels={"value":"Recorded value"},title=f"{rid}: waveform"),width="stretch")
    w=win[win.recording_id==rid]
    st.plotly_chart(px.line(w,x="sample_start",y=cs,title="Window RMS (500 samples per window)",labels={"value":"RMS"}),width="stretch")
with tabs[1]:
    st.dataframe(audit.loc[audit.variable.isin(cs)],width="stretch",hide_index=True)
    st.plotly_chart(px.bar(j,x="channel_id",y="iqr_flag_pct",title="IQR screening flags (%) — not confirmed artifacts"),width="stretch")
    st.plotly_chart(px.box(g[cs],title="Recorded values by channel",points=False),width="stretch")
with tabs[2]:
    st.plotly_chart(px.imshow(corrs[rid].loc[cs,cs],zmin=-1,zmax=1,color_continuous_scale="RdBu_r",title="Within-recording Pearson correlation"),width="stretch")
    st.caption("Correlation is descriptive, not neural connectivity or causation.")
with tabs[3]:
    st.plotly_chart(px.scatter(recs,x="mean_channel_sd",y="rms",hover_name="recording_id",title="Recording-level feature summaries"),width="stretch")
    st.dataframe(j,width="stretch",hide_index=True)
    st.download_button("Download channel audit CSV",audit.to_csv(index=False),"final_summary.csv","text/csv")
st.caption("Interpretation limited by lack of independently confirmed recording conditions, sampling rate and units.")
