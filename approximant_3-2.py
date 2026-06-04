import numpy as np

slope = 3/2

# Step 1: physical basis for slope=3/2
E = np.array([
    [1,    0,   0],
    [slope,1,   0],
    [0, slope,  1],
    [0,   0, slope],
    [0,   0,   0],
    [0,   0,   0]
], dtype=float)

Q, _ = np.linalg.qr(E)
phys_basis = Q[:, :3]
internal_basis = Q[:, 3:]

# Step 2: generate F-centered Z^6
R = 6
grid = np.mgrid[-R:R+1, -R:R+1, -R:R+1, -R:R+1, -R:R+1, -R:R+1]
points6d = grid.reshape(6, -1).T
mask_f = (points6d.sum(axis=1) % 2 == 0)
points6d = points6d[mask_f]

# Step 3: project into phys/internal
phys = points6d @ phys_basis
internal = points6d @ internal_basis

# Step 4: cut with window in internal space
mask = np.all(np.abs(internal) < 0.5, axis=1)
phys_kept = phys[mask]

# Step 5: find cell vectors (project (2,-3,0,0,0,0)-style generators)
gens6d = np.array([
    [ 2, -3,  0, 0, 0, 0],
    [ 0,  2, -3, 0, 0, 0],
    [ 0,  0,  2,-3, 0, 0]
], dtype=float)
cell_vectors = gens6d @ phys_basis
cell_volume = abs(np.linalg.det(cell_vectors))

print("Unit cell vectors (3x3):")
print(cell_vectors)
print("Unit cell volume:", cell_volume)

# Step 6: wrap points into one unit cell
coords = np.linalg.solve(cell_vectors.T, phys_kept.T).T % 1.0

print("Fractional coords inside cell (first 20):")
print(coords[:20])

# Reduce to unique motif sites
tol = 1e-6
coords_uniq = np.unique(np.round(coords, 6), axis=0)

print("Unique motif coordinates:", coords_uniq.shape[0])
print(coords_uniq[:20])

def write_cif(filename, cell_vectors, coords, sym="P1"):
    """
    Write a minimal CIF file for the approximant.
    cell_vectors: 3x3 array of unit cell vectors in Cartesian space
    coords: Nx3 fractional coordinates inside the unit cell
    sym: space group (default P1)
    """
    # Compute cell lengths and angles
    a_vec, b_vec, c_vec = cell_vectors
    a = np.linalg.norm(a_vec)
    b = np.linalg.norm(b_vec)
    c = np.linalg.norm(c_vec)

    alpha = np.degrees(np.arccos(np.dot(b_vec, c_vec) / (b*c)))
    beta  = np.degrees(np.arccos(np.dot(a_vec, c_vec) / (a*c)))
    gamma = np.degrees(np.arccos(np.dot(a_vec, b_vec) / (a*b)))

    with open(filename, "w") as f:
        f.write("data_approximant\n")
        f.write("_symmetry_space_group_name_H-M    '{}'\n".format(sym))
        f.write("_cell_length_a    {:.6f}\n".format(a))
        f.write("_cell_length_b    {:.6f}\n".format(b))
        f.write("_cell_length_c    {:.6f}\n".format(c))
        f.write("_cell_angle_alpha {:.6f}\n".format(alpha))
        f.write("_cell_angle_beta  {:.6f}\n".format(beta))
        f.write("_cell_angle_gamma {:.6f}\n".format(gamma))
        f.write("loop_\n")
        f.write("_atom_site_label\n")
        f.write("_atom_site_fract_x\n")
        f.write("_atom_site_fract_y\n")
        f.write("_atom_site_fract_z\n")
        for i, xyz in enumerate(coords, start=1):
            f.write("X{}  {:.6f}  {:.6f}  {:.6f}\n".format(i, *xyz))

# Example usage:
write_cif("approximant_3_2.cif", cell_vectors, coords_uniq)
print("CIF written to approximant_3_2.cif")
