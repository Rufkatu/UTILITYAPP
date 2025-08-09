import streamlit as st
import pandas as pd
import numpy as np
import open3d as o3d
import tempfile
import os

# Load point cloud from CSV
def load_point_cloud(csv_path):
    df = pd.read_csv(csv_path)
    csv_path = "C:\Users\bro\Desktop\FRESH START\CODES\Hole Azimuth Input File - Sample.csv"
    points = df.iloc[:, :3].values  # Assumes first 3 columns are x, y, z
    return points

# Compute center of top/bottom slice
def get_slice_center(points, axis=2, slice_thickness=0.01, stretop=True):
    sorted_points = points[points[:, axis].argsort()]
    z_values = sorted_points[:, axis]

    if top:
        slice_z = z_values[-1] - slice_thickness
        slice_points = sorted_points[sorted_points[:, axis] >= slice_z]
    else:
        slice_z = z_values[0] + slice_thickness
        slice_points = sorted_points[sorted_points[:, axis] <= slice_z]

    center = np.mean(slice_points, axis=0)
    return center

# Compute trajectory line
def compute_trajectory_line(points, slice_thickness=0.01):
    bottom_center = get_slice_center(points, axis=2, slice_thickness=slice_thickness, top=False)
    top_center = get_slice_center(points, axis=2, slice_thickness=slice_thickness, top=True)
    return np.array([bottom_center, top_center]), bottom_center, top_center

# Visualize point cloud and trajectory using Open3D
def visualize_trajectory(points, line):
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(points)

    line_set = o3d.geometry.LineSet()
    line_set.points = o3d.utility.Vector3dVector(line)
    line_set.lines = o3d.utility.Vector2iVector([[0, 1]])
    line_set.colors = o3d.utility.Vector3dVector([[1, 0, 0]])  # Red trajectory line

    o3d.visualization.draw_geometries([pcd, line_set])

# Streamlit UI
st.set_page_config(page_title="CSV Hole Trajectory Analyzer", layout="centered")
st.title("📊 Hole Trajectory Line from CSV Point Cloud")
st.markdown("Upload a `.csv` file with x, y, z columns to compute and visualize the drilling trajectory.")

uploaded_file = st.file_uploader("Upload CSV File", type=["csv"])
slice_thickness = st.slider("Slice Thickness (meters)", 0.001, 0.1, 0.01, step=0.001)

if uploaded_file:
    # Save uploaded CSV to temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    # Load points and compute trajectory
    try:
        points = load_point_cloud(tmp_path)
        trajectory_line, bottom_center, top_center = compute_trajectory_line(points, slice_thickness)

        st.success("✅ Trajectory computed successfully!")
        st.write("🔻 **Bottom Center**:", bottom_center)
        st.write("🔺 **Top Center**:", top_center)

        if st.button("🎯 Visualize Trajectory (Open3D)"):
            visualize_trajectory(points, trajectory_line)

    except Exception as e:
        st.error(f"❌ Error processing file: {e}")

    # Clean up temp file
    os.remove(tmp_path)
