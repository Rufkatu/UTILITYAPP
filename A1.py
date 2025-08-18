import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st.title("Hole Centerline Estimation from Point Cloud 🕳📏")

# Upload CSV
uploaded_file = st.file_uploader("Upload point cloud CSV", type="csv")

if uploaded_file:
    # Load CSV
    df = pd.read_csv(uploaded_file, header=None)

    # Rename columns
    if len(df.columns) >= 3:
        df.columns = ["X", "Y", "Z"] + list(df.columns[3:])

    st.write("Preview of data:", df.head())

    # % of points at top/bottom to use for center estimation
    percent = 0.01  # top/bottom 1%

    # Sort by Z
    df_sorted = df.sort_values(by="Z", ascending=True)

    # Bottom slice
    n_bottom = max(3, int(len(df) * percent))
    bottom_points = df_sorted.head(n_bottom)
    bottom_center = [
        bottom_points["X"].mean(),
        bottom_points["Y"].mean(),
        bottom_points["Z"].mean()
    ]

    # Top slice
    n_top = max(3, int(len(df) * percent))
    top_points = df_sorted.tail(n_top)
    top_center = [
        top_points["X"].mean(),
        top_points["Y"].mean(),
        top_points["Z"].mean()
    ]

    # Create straight line between centers
    center_line_x = [top_center[0], bottom_center[0]]
    center_line_y = [top_center[1], bottom_center[1]]
    center_line_z = [top_center[2], bottom_center[2]]

    # Show results
    st.subheader("Estimated Centers")
    st.write(f"Top Center: {top_center}")
    st.write(f"Bottom Center: {bottom_center}")

    # Plot 3D
    fig = go.Figure()


    # Point cloud
    fig.add_trace(go.Scatter3d(
        x=df["X"], y=df["Y"], z=df["Z"],
        mode='markers',
        marker=dict(size=2, color=df["Z"], colorscale="Viridis"),
        name="Point Cloud"
    ))

    # Top & bottom center points
    fig.add_trace(go.Scatter3d(
        x=[top_center[0], bottom_center[0]],
        y=[top_center[1], bottom_center[1]],
        z=[top_center[2], bottom_center[2]],
        mode='markers+lines',
        marker=dict(size=5, color="red"),
        line=dict(color="red", width=4),
        name="Estimated Centerline"
    ))

    fig.update_layout(
        scene=dict(
            xaxis_title="X",
            yaxis_title="Y",
            zaxis_title="Z"
        ),
        margin=dict(l=0, r=0, t=0, b=0)
    )

    st.plotly_chart(fig, use_container_width=True)
