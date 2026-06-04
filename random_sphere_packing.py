import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# Parameters
num_spheres = 300       # Total number of spheres
box_size = 10           # Size of the cubic box
small_radius = 1      # Radius of small spheres
large_radius = 1.613      # Radius of large spheres
ratio_large_to_small = 1 / 6.3  # Ratio of large to small spheres

# Calculate the number of each type based on the ratio
num_large = int(num_spheres * ratio_large_to_small / (1 + ratio_large_to_small))
num_small = num_spheres - num_large

# Prepare lists to store positions and radii
sphere_positions = []
sphere_radii = []

# Function to check overlap
def is_overlapping(pos, radius, existing_positions, existing_radii):
    for p, r in zip(existing_positions, existing_radii):
        if np.linalg.norm(pos - p) < (radius + r):
            return True
    return False

# Generate initial positions with no overlap
for _ in range(num_large):
    placed = False
    while not placed:
        pos = np.random.uniform(large_radius, box_size - large_radius, size=3)
        if not is_overlapping(pos, large_radius, sphere_positions, sphere_radii):
            sphere_positions.append(pos)
            sphere_radii.append(large_radius)
            placed = True

for _ in range(num_small):
    placed = False
    while not placed:
        pos = np.random.uniform(small_radius, box_size - small_radius, size=3)
        if not is_overlapping(pos, small_radius, sphere_positions, sphere_radii):
            sphere_positions.append(pos)
            sphere_radii.append(small_radius)
            placed = True

# Annealing function
def anneal_spheres(positions, radii, initial_temp=1.0, cooling_rate=0.95, min_temp=0.01, max_steps=1000):
    temp = initial_temp
    step = 0
    while temp > min_temp and step < max_steps:
        for i, pos in enumerate(positions):
            # Generate a small random displacement for each sphere
            displacement = (np.random.rand(3) - 0.5) * temp
            
            # Check for boundary conditions
            new_pos = pos + displacement
            new_pos = np.clip(new_pos, radii[i], box_size - radii[i])  # Keep spheres within box
            
            # Check for overlap with other spheres
            if not is_overlapping(new_pos, radii[i], np.delete(positions, i, axis=0), np.delete(radii, i)):
                positions[i] = new_pos  # Update position if no overlap
            
        # Reduce temperature
        temp *= cooling_rate
        step += 1
        if step % 100 == 0:
            print(f"Step {step}, Temp {temp:.4f}")

    return positions

# Run the annealing process
sphere_positions = anneal_spheres(sphere_positions, sphere_radii)

# Visualization
fig = plt.figure(figsize=(8, 8))
ax = fig.add_subplot(111, projection='3d')
ax.set_box_aspect([1, 1, 1])

# Plot each sphere
for pos, radius in zip(sphere_positions, sphere_radii):
    u, v = np.mgrid[0:2*np.pi:20j, 0:np.pi:10j]
    x = radius * np.cos(u) * np.sin(v) + pos[0]
    y = radius * np.sin(u) * np.sin(v) + pos[1]
    z = radius * np.cos(v) + pos[2]
    ax.plot_surface(x, y, z, color=np.random.rand(3,), shade=True, alpha=0.6)

ax.set_xlim([0, box_size])
ax.set_ylim([0, box_size])
ax.set_zlim([0, box_size])
ax.set_title('Annealed Sphere Packing')
plt.show()
