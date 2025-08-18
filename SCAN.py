# multi_hole_pca_centerline.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import math
import io
from sklearn.decomposition import PCA

st.set_page_config(layout="wide", page_title="Multi-hole PCA Centerline Analyzer")
st.title("Multi-hole PCA Centerline Analyzer 🕳️📐")

st.markdown(
    "Upload one or more CSV files containing point cloud coordinates (X, Y, Z). "
    "This app fits a PCA best-fit axis for each hole, returns top/bottom axis endpoints, "
    "and computes inclination & azimuth."
)

uploaded_files = st.file_uploader(
    "Upload point cloud CSV files (X, Y, Z)", accept_multiple_files=True, type="csv"
)

# User options
with st.expander("Advanced options (optional)"):
    min_points = st.number_input(
        "Minimum points per file to process",
        min_value=3,
        value=20,
        help="Files with fewer points will be skipped."
    )
    endpoint_buffer = st.number_input(
        "Extend axis endpoints by (meters) (0 = use extreme projections)",
        min_value=0.0,
        value=0.0,
        step=0.1,
        help="If >0, extend the axis beyond min/max projection to make the line slightly longer for visualization."
    )

if not uploaded_files:
    st.info("Upload one or more CSV files to begin.")
    st.stop()

results = []
fig = go.Figure()
color_cycle = [
    "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728",
    "#9467bd", "#8c564b", "#e377c2", "#7f7f7f",
    "#bcbd22", "#17becf"
]

for idx, f in enumerate(uploaded_files):
    try:
        df = pd.read_csv(f, header=None)
    except Exception as e:
        st.warning(f"Could not read {f.name}: {e}")
        continue

    # Try to infer X,Y,Z columns. Accept both headerless (first 3 cols) or headered (X,Y,Z).
    if df.shape[1] < 3:
        st.warning(f"File {f.name} has fewer than 3 columns — skipping.")
        continue

    # If the file includes headers like 'X','Y','Z', attempt to use them
    if set(map(str.lower, df.iloc[0].astype(str).tolist())) >= {"x", "y", "z"}:
        # If the first row is header strings, reload with header=0
        df = pd.read_csv(f, header=0)
    # Now ensure columns exist
    if df.shape[1] >= 3:
        df = df.iloc[:, :3]
        df.columns = ["X", "Y", "Z"]
    else:
        st.warning(f"File {f.name} couldn't be parsed to X,Y,Z — skipping.")
        continue

    # Drop NaNs and check count
    df = df.dropna(subset=["X", "Y", "Z"])
    if len(df) < min_points:
        st.warning(f"File {f.name} has only {len(df)} points (<{min_points}) — skipping.")
        continue

    points = df[["X", "Y", "Z"]].values.astype(float)

    # PCA centered about mean
    mean_pt = points.mean(axis=0)
    pca = PCA(n_components=3)
    pca.fit(points - mean_pt)
    main_dir = pca.components_[0]  # principal axis (unit vector)

    # Project points onto axis
    projections = (points - mean_pt) @ main_dir  # scalar projection per point

    min_proj = projections.min()
    max_proj = projections.max()

    # Optionally extend endpoints for visualization
    if endpoint_buffer > 0:
        # extend both ends by buffer length (in meters) along the axis
        min_proj -= endpoint_buffer
        max_proj += endpoint_buffer

    # Compute axis endpoints in XYZ
    bottom_center = mean_pt + min_proj * main_dir
    top_center = mean_pt + max_proj * main_dir

    # Ensure top has larger Z (so naming is consistent) - swap if needed
    if top_center[2] < bottom_center[2]:
        top_center, bottom_center = bottom_center, top_center
        # flip direction vector so it points downwards (optional)
        main_dir = -main_dir

    # Compute vector from top to bottom (downward)
    vec = bottom_center - top_center
    dx, dy, dz = vec[0], vec[1], vec[2]
    horizontal_dist = math.hypot(dx, dy)

    # Inclination: 0° = horizontal, 90° = vertical down
    inclination_deg = math.degrees(math.atan2(abs(dz), horizontal_dist))

    # Azimuth: 0° = North, increases clockwise (0..360)
    # Use atan2(dx, dy) to reference North, as commonly used in surveying
    azimuth_rad = math.atan2(dx, dy)
    azimuth_deg = (math.degrees(azimuth_rad) + 360) % 360

    results.append({
        "Hole": f.name,
        "Top X": top_center[0],
        "Top Y": top_center[1],
        "Top Z": top_center[2],
        "Bottom X": bottom_center[0],
        "Bottom Y": bottom_center[1],
        "Bottom Z": bottom_center[2],
        "Inclination (°)": inclination_deg,
        "Azimuth (°)": azimuth_deg,
        "Points": len(df)
    })

    # Add point cloud trace (use a different color per file)
    color = color_cycle[idx % len(color_cycle)]
    fig.add_trace(go.Scatter3d(
        x=df["X"], y=df["Y"], z=df["Z"],
        mode='markers',
        marker=dict(size=2, color=df["Z"], colorscale='Viridis', opacity=0.7),
        name=f"{f.name} (points)"
    ))

    # Add centerline (axis) trace
    fig.add_trace(go.Scatter3d(
        x=[top_center[0], bottom_center[0]],
        y=[top_center[1], bottom_center[1]],
        z=[top_center[2], bottom_center[2]],
        mode='lines+markers',
        marker=dict(size=4, color=color),
        line=dict(color=color, width=5),
        name=f"{f.name} axis"
    ))

# Show results table and download button
if not results:
    st.warning("No valid holes processed. Check your CSVs or adjust options.")
    st.stop()

results_df = pd.DataFrame(results)
st.subheader("Results")
st.dataframe(results_df.style.format({
    "Top X": "{:.3f}", "Top Y": "{:.3f}", "Top Z": "{:.3f}",
    "Bottom X": "{:.3f}", "Bottom Y": "{:.3f}", "Bottom Z": "{:.3f}",
    "Inclination (°)": "{:.2f}", "Azimuth (°)": "{:.2f}"
}), height=300)

# CSV download
csv_buf = io.StringIO()
results_df.to_csv(csv_buf, index=False)
st.download_button(
    label="📥 Download results CSV",
    data=csv_buf.getvalue(),
    file_name="multi_hole_pca_results.csv",
    mime="text/csv"
)

# 3D Plot
st.subheader("3D Visualization")
fig.update_layout(
    scene=dict(
        xaxis=dict(title="X"),
        yaxis=dict(title="Y"),
        zaxis=dict(title="Z", autorange='auto'),
    ),
    margin=dict(l=0, r=0, t=0, b=0),
    height=700
)
st.plotly_chart(fig, use_container_width=True)
