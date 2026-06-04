import numpy as np
import matplotlib.pyplot as plt

# Define golden ratio
phi = (1 + np.sqrt(5)) / 2

# Define a 5D lattice of points
def generate_lattice(n_points):
    points = []
    for i in range(n_points):
        vec = np.ones((-10, 10, 5))  # 5D random vector
        points.append(vec)
    return np.array(points)

# Project the lattice points onto 2D
def project_to_2d(points):
    projection_matrix = np.array([
        [1, 0, -1, 0, 0],
        [0, 1, 0, -1, 0]
    ])  # You can adjust this matrix for different projections
    return points @ projection_matrix.T

# Filter points within an acceptance window
def acceptance_window(points, width=0.1):
    return points[np.abs(points[:, 0]) < width]

# Generate points and plot them
points_5d = generate_lattice(1000)
projected_points = project_to_2d(points_5d)
filtered_points = acceptance_window(projected_points, width=5)

plt.scatter(filtered_points[:, 0], filtered_points[:, 1], s=5)
plt.gca().set_aspect('equal', adjustable='box')
plt.show()
