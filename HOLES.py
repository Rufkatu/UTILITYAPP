import streamlit as st
import pandas as pd
import numpy as np
import io
import math

st.set_page_config(page_title="Hole Centerline Calculator", layout="wide")
st.title("⛏️ Multi-Hole Centerline Calculator")

# ---- File Upload ----
uploaded_file = st.file_uploader("Upload your point cloud CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)

    st.write("Preview of Uploaded Data:")
    st.dataframe(df.head())

    # Ensure CSV contains expected columns
    required_cols = ["HoleID", "X", "Y", "Z"]
    if not all(col in df.columns for col in required_cols):
        st.error(f"CSV must contain the following columns: {required_cols}")
    else:
        results = []

        for hole_id, group in df.groupby("HoleID"):
            # Sort points by Z (height)
            group_sorted = group.sort_values(by="Z", ascending=False)

            # Top center = mean of top 5% of points
            top_n = max(1, int(len(group_sorted) * 0.05))
            top_points = group_sorted.head(top_n)
            top_center = top_points[["X", "Y", "Z"]].mean().values

            # Bottom center = mean of bottom 5% of points
            bottom_points = group_sorted.tail(top_n)
            bottom_center = bottom_points[["X", "Y", "Z"]].mean().values

            # Vector between top and bottom centers
            dx = bottom_center[0] - top_center[0]
            dy = bottom_center[1] - top_center[1]
            dz = bottom_center[2] - top_center[2]

            # Inclination (degrees from horizontal)
            horizontal_dist = math.sqrt(dx**2 + dy**2)
            inclination = math.degrees(math.atan2(dz, horizontal_dist))

            # Azimuth (bearing from North, degrees clockwise)
            azimuth = (math.degrees(math.atan2(dx, dy)) + 360) % 360

            results.append({
                "HoleID": hole_id,
                "Top_X": top_center[0],
                "Top_Y": top_center[1],
                "Top_Z": top_center[2],
                "Bottom_X": bottom_center[0],
                "Bottom_Y": bottom_center[1],
                "Bottom_Z": bottom_center[2],
                "Inclination_deg": inclination,
                "Azimuth_deg": azimuth
            })

        results_df = pd.DataFrame(results)

        st.subheader("Calculated Hole Centerlines")
        st.dataframe(results_df)

        # ---- CSV Download ----
        csv_buffer = io.StringIO()
        results_df.to_csv(csv_buffer, index=False)
        st.download_button(
            label="📥 Download Results as CSV",
            data=csv_buffer.getvalue(),
            file_name="hole_centerlines.csv",
            mime="text/csv"
        )