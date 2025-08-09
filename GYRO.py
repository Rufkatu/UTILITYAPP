import open3d as o3d
import numpy as np
import matplotlib as mp
import pandas as pd

def load_point_cloud(file_path):
    # Supports .ply, .pcd, .xyz, .txt (as long as format is x y z per line)
    file_path = r"C:\Users\bro\Desktop\FRESH START\CODES\Hole Azimuth Input File - Sample.csv"
    pcd = o3d.io.read_point_cloud(file_path)
    return np.asarray(pcd.points)

def get_slice_center(points, axis=2, slice_thickness=0.01, top=True):
    """
    axis: 0 for x, 1 for y, 2 for z
    top=True gets top slice, False gets bottom slice
    """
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


def compute_trajectory_line(file_path, slice_thickness=0.01):
    points = load_point_cloud(file_path)

    bottom_center = get_slice_center(points, axis=2, slice_thickness=slice_thickness, top=False)
    top_center = get_slice_center(points, axis=2, slice_thickness=slice_thickness, top=True)

    print("Bottom Center:", bottom_center)
    print("Top Center:", top_center)

    # Define the line as a numpy array (start and end point)
    line = np.array([bottom_center, top_center])

    return line


# Example usage
file_path = "hole_point_cloud.ply"  # Change to your actual file path
trajectory_line = compute_trajectory_line(file_path)


# Optional: visualize using Open3D
def visualize_trajectory(file_path, line):
    pcd = o3d.io.read_point_cloud(file_path)
    line_set = o3d.geometry.LineSet()
    line_set.points = o3d.utility.Vector3dVector(line)
    line_set.lines = o3d.utility.Vector2iVector([[0, 1]])
    line_set.colors = o3d.utility.Vector3dVector([[1, 0, 0]])  # Red line

    o3d.visualization.draw_geometries([pcd, line_set])

# Uncomment to view
# visualize_trajectory(file_path, trajectory_line)
