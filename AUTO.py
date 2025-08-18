import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st.title("Point Cloud Hole Analyzer 🕳📏")

# Upload CSV
uploaded_file = st.file_uploader("Upload point cloud CSV", type=["csv"])

if uploaded_file:
    # Load data
    df = pd.read_csv(uploaded_file, header=None)

    # If file has headers like X,Y,Z, rename them
    if len(df.columns) >= 3:
        df.columns = ["X", "Y", "Z"] + list(df.columns[3:])

    st.write("Preview of data:", df.head())

    # Get top and bottom layers
    z_max = df["Z"].max()
    z_min = df["Z"].min()

    # Filter near top and bottom (in case points are not exactly equal)
    top_points = df[df["Z"] >= z_max - 1e-6]
    bottom_points = df[df["Z"] <= z_min + 1e-6]

    # Calculate center points
    top_center = [top_points["X"].mean(), top_points["Y"].mean(), z_max]
    bottom_center = [bottom_points["X"].mean(), bottom_points["Y"].mean(), z_min]

    st.write(f"Top Center: {top_center}")
    st.write(f"Bottom Center: {bottom_center}")

    # Plot
    fig = go.Figure()

    # Add point cloud
    fig.add_trace(go.Scatter3d(
        x=df["X"], y=df["Y"], z=df["Z"],
        mode='markers',
        marker=dict(size=2, color=df["Z"], colorscale='Viridis'),
        name='Point Cloud'
    ))

    # Add top & bottom centers
    fig.add_trace(go.Scatter3d(
        x=[top_center[0], bottom_center[0]],
        y=[top_center[1], bottom_center[1]],
        z=[top_center[2], bottom_center[2]],
        mode='markers+lines',
        marker=dict(size=5, color='red'),
        line=dict(color='red', width=4),
        name='Center Line'
    ))

    fig.update_layout(
        scene=dict(
            xaxis_title='X',
            yaxis_title='Y',
            zaxis_title='Z',
        ),
        margin=dict(l=0, r=0, t=0, b=0)
    )

    st.plotly_chart(fig, use_container_width=True)
