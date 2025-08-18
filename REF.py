# app.py (robust headers + multi-hole PCA centerline)
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import math
import io

st.set_page_config(page_title="Multi-Hole Centerline (Robust CSV Headers)", layout="wide")
st.title("🕳️ Multi-Hole Centerline Analyzer (Robust CSV Headers)")

st.markdown(
    "Upload a CSV of point clouds. This app will: "
    "1) auto-detect your column names (Hole ID, X, Y, Z), "
    "2) compute top & bottom centers using surrounding points + PCA axis, "
    "3) output inclination & azimuth, and "
    "4) let you download results."
)

# -------- Options --------
with st.sidebar:
    st.header("Options")
    percentile = st.slider("Top/Bottom percentile (%)", 0.5, 10.0, 1.0, 0.5)
    min_points = st.number_input("Minimum points per hole", 3, 100000, 20, 1)
    endpoint_buffer = st.number_input("Endpoint buffer (units)", 0.0, 1e6, 0.0, 0.1)
    show_3d = st.checkbox("Show 3D visualization", True)

uploaded = st.file_uploader("Upload CSV (any header names OK)", type=["csv"])
if not uploaded:
    st.info("Tip: headers like HoleID/HOLE_ID, X/Easting, Y/Northing, Z/Elevation/Depth all work.")
    st.stop()

# Try flexible parsing (lets pandas guess delimiter)
try:
    df = pd.read_csv(uploaded, engine="python")
except Exception:
    # fallback: assume comma with header
    uploaded.seek(0)
    df = pd.read_csv(uploaded)

st.subheader("Preview")
st.dataframe(df.head(50))

# ---------- Flexible header detection ----------
def norm(s):
    return str(s).strip().lower().replace("-", "").replace("_", "").replace(" ", "")

name_map = {norm(c): c for c in df.columns}

SYN = {
    "hole": {"holeid","hole_id","hole","borehole","collarid","holename","name","id"},
    "x": {"x","easting","xcoord","xcoordinate","xm","x_m"},
    "y": {"y","northing","ycoord","ycoordinate","ym","y_m"},
    "z": {"z","elevation","zcoord","zcoordinate","zm","z_m","rl","reducedlevel","depth"}
}

def find_col(kinds):
    for k in kinds:
        if k in name_map:
            return name_map[k]
    return None

hole_col = find_col(SYN["hole"])
x_col    = find_col(SYN["x"])
y_col    = find_col(SYN["y"])
z_col    = find_col(SYN["z"])

# If any missing, let user pick via dropdowns
if not all([hole_col, x_col, y_col, z_col]):
    st.warning("Couldn’t auto-detect all columns. Please select them below.")
    with st.expander("Select columns"):
        hole_col = st.selectbox("Hole ID column", df.columns, index=0 if hole_col is None else df.columns.get_loc(hole_col))
        x_col    = st.selectbox("X column", df.columns, index=1 if x_col is None else df.columns.get_loc(x_col))
        y_col    = st.selectbox("Y column", df.columns, index=2 if y_col is None else df.columns.get_loc(y_col))
        z_col    = st.selectbox("Z column", df.columns, index=3 if z_col is None else df.columns.get_loc(z_col))

# Final sanity check
if len({hole_col, x_col, y_col, z_col}) < 4:
    st.error("Columns must be distinct for Hole ID, X, Y, Z.")
    st.stop()

# Clean + cast
df = df.dropna(subset=[hole_col, x_col, y_col, z_col]).copy()
for c in [x_col, y_col, z_col]:
    df[c] = pd.to_numeric(df[c], errors="coerce")
df = df.dropna(subset=[x_col, y_col, z_col])

if df.empty:
    st.error("No valid numeric X/Y/Z rows after cleaning.")
    st.stop()

# ---------- Math helpers ----------
def principal_axis(pts):
    # SVD-based PCA (no sklearn): returns mean and principal direction (unit)
    mean = pts.mean(axis=0)
    A = pts - mean
    _, _, vt = np.linalg.svd(A, full_matrices=False)
    d = vt[0]
    return mean, d

results = []
fig = go.Figure()

groups = df.groupby(hole_col)
for i, (hid, g) in enumerate(groups):
    pts = g[[x_col, y_col, z_col]].values.astype(float)
    if len(pts) < min_points:
        st.info(f"Skipping {hid}: only {len(pts)} points (<{min_points}).")
        continue

    # PCA axis
    mean_pt, main_dir = principal_axis(pts)

    # Axis projections
    t = (pts - mean_pt) @ main_dir
    tmin, tmax = t.min(), t.max()
    if endpoint_buffer > 0:
        tmin -= endpoint_buffer
        tmax += endpoint_buffer

    end_low  = mean_pt + tmin * main_dir
    end_high = mean_pt + tmax * main_dir
    # Make "top" the one with larger Z
    top_center, bottom_center = (end_high, end_low) if end_high[2] >= end_low[2] else (end_low, end_high)

    # Refine centers using surrounding points by Z percentile (robust to noise)
    z_top_thr = np.percentile(pts[:, 2], 100 - percentile)
    z_bot_thr = np.percentile(pts[:, 2], percentile)
    top_slice = pts[pts[:, 2] >= z_top_thr]
    bot_slice = pts[pts[:, 2] <= z_bot_thr]
    if len(top_slice) >= 3:
        top_center = np.array([top_slice[:,0].mean(), top_slice[:,1].mean(), top_slice[:,2].mean()])
    if len(bot_slice) >= 3:
        bottom_center = np.array([bot_slice[:,0].mean(), bot_slice[:,1].mean(), bot_slice[:,2].mean()])

    # Orientation (top -> bottom)
    vec = bottom_center - top_center
    dx, dy, dz = vec
    horiz = math.hypot(dx, dy)

    # Inclination (0°=horizontal, 90°=vertical down)
    inclination_deg = math.degrees(math.atan2(abs(dz), horiz))
    # Azimuth (0°=North, clockwise). Using atan2(dx, dy) => North reference
    az = (math.degrees(math.atan2(dx, dy)) + 360) % 360

    results.append({
        "HoleID": hid,
        "Top_X": top_center[0], "Top_Y": top_center[1], "Top_Z": top_center[2],
        "Bottom_X": bottom_center[0], "Bottom_Y": bottom_center[1], "Bottom_Z": bottom_center[2],
        "Inclination_deg": inclination_deg,
        "Azimuth_deg": az,
        "Points": len(pts)
    })

    if show_3d:
        fig.add_trace(go.Scatter3d(
            x=pts[:,0], y=pts[:,1], z=pts[:,2],
            mode="markers", marker=dict(size=2, opacity=0.6),
            name=f"{hid} points", showlegend=False
        ))
        fig.add_trace(go.Scatter3d(
            x=[top_center[0], bottom_center[0]],
            y=[top_center[1], bottom_center[1]],
            z=[top_center[2], bottom_center[2]],
            mode="lines+markers",
            marker=dict(size=4),
            line=dict(width=5),
            name=f"{hid} centerline"
        ))

if not results:
    st.error("No holes processed — check your selections and data.")
    st.stop()

res_df = pd.DataFrame(results)
st.subheader("Results")
st.dataframe(res_df.style.format({
    "Top_X":"{:.3f}","Top_Y":"{:.3f}","Top_Z":"{:.3f}",
    "Bottom_X":"{:.3f}","Bottom_Y":"{:.3f}","Bottom_Z":"{:.3f}",
    "Inclination_deg":"{:.2f}","Azimuth_deg":"{:.2f}"
}), height=320)

# Download CSV
buf = io.StringIO()
res_df.to_csv(buf, index=False)
st.download_button("📥 Download results CSV", buf.getvalue(), "centerline_results.csv", "text/csv")

if show_3d:
    st.subheader("3D Visualization")
    fig.update_layout(
        scene=dict(xaxis_title="X", yaxis_title="Y", zaxis_title="Z", aspectmode="data"),
        margin=dict(l=0, r=0, t=0, b=0),
        height=700
    )
    st.plotly_chart(fig, use_container_width=True)
