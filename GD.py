import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from DT import Uploaded_file
from GR import uploaded_file

st.title("Point Cloud data Gyro Survey 📏🏹")

# Upload csv
uploaded_file = st.file_uploader("upload point cloud csv", type=["CSV"])
if uploaded_file:
    df = pd.read_csv(uploaded_file, header=None)
    if len(df.columns) >= 3:
        df.columns = ["X","Y","Z"] + list(df.columns[3:])

    st.write("Preview of data:", df.head())

# Get top and bottom layers
z_max = df["Z"].max()
z_min = df["Z"].min()

top_points = df[df["Z"] >= z_max - 1e-6]
bottom_points = df[df["Z"] <= z_min - 1e+6]
