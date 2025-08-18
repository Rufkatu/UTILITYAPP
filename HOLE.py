import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import math
from io import BytesIO

st.title("Hole Centerline Analyzer 📍🕳")

# Upload CSV
uploaded_file = st.file_uploader("Upload point cloud CSV (X,Y,Z)", type="csv")

if uploaded_file:
    # Load point cloud
    df = pd.read_csv(uploaded_file, header=None)

    # Assign column names
    df.columns = ["X", "Y", "Z"] + list(df.columns[3:])
    st.write("Preview of data:", df.head())

    # Top and bottom thresholds (1% of points)
    top_threshold = np.percentile(df["Z"], 99)
    bottom_threshold = np.percentile(df["Z"], 1)

    # Get top and bottom surrounding points
    top_points = df[df["Z"] >= top_threshold]
    bottom_points = df[df["Z"] <= bottom_threshold]

    # Calculate centers
    top_center = np.array([top_points["X"].mean(),
                           top_points["Y"].mean(),
                           top_points["Z"].mean()])

    bottom_center = np.array([bottom_points["X"].mean(),
                              bottom_points["Y"].mean(),
                              bottom_points["Z"].mean()])

    st.subheader("Calculated Centers")
    st.write(f"Top Center: {top_center}")
    st.write(f"Bottom Center: {bottom_center}")

    # Vector from bottom to top
    vector = top_center - bottom_center

    # Inclination (dip) in degrees
    inclination = math.degrees(math.atan2(vector[2], np.linalg.norm(vector[:2])))

    # Azimuth in degrees (0° = North, clockwise)
    azimuth = math.degrees(math.atan2(vector[0], vector[1]))
    if azimuth < 0:
        azimuth += 360

    st.subheader("Line Orientation")
    st.write(f"Inclination (Dip): {inclination:.2f}°")
    st.write(f"Azimuth: {azimuth:.2f}°")

    # Create DataFrame for export
    export_df = pd.DataFrame({
        "Point": ["Top Center", "Bottom Center"],
        "X": [top_center[0], bottom_center[0]],
        "Y": [top_center[1], bottom_center[1]],
        "Z": [top_center[2], bottom_center[2]]
    })

    # Convert to CSV for download
    csv_buffer = BytesIO()
    export_df.to_csv(csv_buffer, index=False)
    st.download_button(
        label="Download Center Points CSV",
        data=csv_buffer.getvalue(),
        file_name="center_points.csv",
        mime="text/csv"
    )

    # Plot point cloud and line
    fig = go.Figure()

    fig.add_trace(go.Scatter3d(
        x=df["X"], y=df["Y"], z=df["Z"],
        mode='markers',
        marker=dict(size=2, color=df["Z"], colorscale='Viridis'),
        name='Point Cloud'
    ))

    fig.add_trace(go.Scatter3d(
        x=[top_center[0], bottom_center[0]],
        y=[top_center[1], bottom_center[1]],
        z=[top_center[2], bottom_center[2]],
        mode='markers+lines',
        marker=dict(size=6, color='red'),
        line=dict(color='red', width=5),
        name='Center Line'
    ))

    fig.update_layout(
        scene=dict(
            xaxis_title='X',
            yaxis_title='Y',
            zaxis_title='Z'
        ),
        margin=dict(l=0, r=0, t=0, b=0)
    )

    st.plotly_chart(fig, use_container_width=True)