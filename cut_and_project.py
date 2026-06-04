import numpy as np
import matplotlib.pyplot as plt

# --- Step 1: Generate random 6D points ---
# np.random.seed(0)
# points = np.random.randn(2000, 6)  # 2000 random points in R^6
points = np.ones((1000, 6))    # generate a 6D grid of points (simple cubic 6D structure)


# --- Step 2: Givens rotations helper ---
def givens_rotation(n, i, j, theta):
    """Return an n x n rotation matrix rotating in plane (i,j) by theta"""
    R = np.eye(n)
    c, s = np.cos(theta), np.sin(theta)
    R[i, i] = c
    R[j, j] = c
    R[i, j] = -s
    R[j, i] = s
    return R

# --- Step 3: Build orientation matrix from some angles ---
def build_rotation_6d(angles):
    """
    angles: dict of {(i,j): theta}, where 0<=i<j<6
    returns: 6x6 rotation matrix
    """
    R = np.eye(6)
    for (i, j), theta in angles.items():
        R = R @ givens_rotation(6, i, j, theta)
    return R

# Example: rotate in (x,u), (y,v), (z,w) planes
angles = {
    (0, 3): np.pi/6,   # rotate x-u
    (1, 4): np.pi/9,   # rotate y-v
    (2, 5): np.pi/4    # rotate z-w
}
R = build_rotation_6d(angles)

# --- Step 4: Define cube subspace basis (first 3 columns of rotation) ---
basis = R[:, :3]  # 6x3, orthonormal basis for subspace

# --- Step 5: Project all points into this subspace ---
proj = points @ basis  # shape (2000,3)

# --- Step 6: Select points inside cube ---
cube_size = 1.5
inside = np.all(np.abs(proj) <= cube_size, axis=1)

# --- Step 7: Visualize ---
fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.scatter(proj[~inside,0], proj[~inside,1], proj[~inside,2],
           color="lightgray", alpha=0.3, s=10)
ax.scatter(proj[inside,0], proj[inside,1], proj[inside,2],
           color="red", s=20)
ax.set_xlabel("e1")
ax.set_ylabel("e2")
ax.set_zlabel("e3")
plt.show()
