import argparse
import time
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import matplotlib.colors as mcolors
import numpy as np
from collections import deque
import random

# A collaborative effort by Gemini 2.5 , GPT-5 mini and Micke

# Try to import a fast KD-tree (optional). If unavailable, fall back to NumPy brute force.
try:
    from scipy.spatial import cKDTree as KDTree  # type: ignore
    _HAVE_KDTREE = True
except Exception:
    KDTree = None
    _HAVE_KDTREE = False


def generate_amorphous_network(num_atoms=50, avg_bond_length=1.0, coordination=3,
                               seed=None, max_attempts_per_neighbor=20,
                               min_separation_factor=0.8, report_every=500,
                               tree_rebuild_every=100, use_grid=True, cutoff_radius_factor=2.0,
                               connect_radius_factor=1.2):
    """
    Generates a 2D amorphous atomic network.

    Args:
        num_atoms (int): The total number of atoms in the network.
        avg_bond_length (float): The average distance between connected atoms.
        coordination (int): The desired number of connections per atom (e.g., 3 for 2D).

    Returns:
        tuple: A tuple containing lists of atom positions and bonds.
    """
    if num_atoms <= 0:
        return [], []

    # Seed RNGs for reproducibility
    if seed is not None:
        np.random.seed(seed)
        random.seed(seed)

    # --- Parameters for Randomness ---
    bond_length_std_dev = avg_bond_length * 0.1
    min_separation = avg_bond_length * min_separation_factor

    # --- Initialization ---
    atoms = [(0.0, 0.0)]  # Start with the first atom at the origin
    bonds = []
    growth_queue = deque([0])
    atom_coordination = {0: 0}

    total_attempts = 0

    # Track parent placement failures to avoid endlessly requeuing impossible parents
    parent_failures = {}
    max_parent_failures = 3

    # Track progress to detect long stalls
    last_atoms_count = len(atoms)
    no_progress_counter = 0
    no_progress_limit = max(10000, num_atoms * 5)

    # KD-tree variables
    tree = None
    tree_dirty = True
    rebuild_every = max(1, int(tree_rebuild_every))

    # Spatial-hash (grid) variables for local neighbor checks
    grid = {}  # map (ix,iy) -> list of atom indices
    cell_size = None

    def rebuild_tree():
        nonlocal tree, tree_dirty
        if not _HAVE_KDTREE:
            tree = None
            tree_dirty = False
            return
        coords = np.array(atoms)
        if len(coords) > 0:
            tree = KDTree(coords)
        else:
            tree = None
        tree_dirty = False

    def cell_coords_of(x, y):
        return int(np.floor(x / cell_size)), int(np.floor(y / cell_size))

    # helper: connect the newly placed atom to nearby existing atoms (respect coordination)
    def connect_nearby(new_idx, nx, ny):
        # radius within which to consider making bonds
        connect_r = connect_radius_factor * avg_bond_length
        candidates = []
        if use_grid and cell_size is not None:
            # check cells within ceil(connect_r / cell_size)
            radius_cells = max(1, int(np.ceil(connect_r / cell_size)))
            cix, ciy = cell_coords_of(nx, ny)
            for dx in range(-radius_cells, radius_cells + 1):
                for dy in range(-radius_cells, radius_cells + 1):
                    for idx in grid.get((cix + dx, ciy + dy), []):
                        if idx == new_idx:
                            continue
                        ax, ay = atoms[idx]
                        if (nx - ax) ** 2 + (ny - ay) ** 2 <= connect_r ** 2:
                            candidates.append(idx)
        elif _HAVE_KDTREE:
            if tree is None or tree_dirty:
                rebuild_tree()
            if tree is not None:
                idxs = tree.query_ball_point([nx, ny], r=connect_r)
                for idx in idxs:
                    if idx == new_idx:
                        continue
                    candidates.append(int(idx))
        else:
            # brute force
            coords = np.array(atoms)
            if coords.size > 0:
                dists = (coords[:, 0] - nx) ** 2 + (coords[:, 1] - ny) ** 2
                for idx, dd in enumerate(dists):
                    if idx == new_idx:
                        continue
                    if dd <= connect_r ** 2:
                        candidates.append(idx)

        # add bonds to candidates while respecting coordination
        for idx in candidates:
            if atom_coordination.get(new_idx, 0) >= coordination:
                break
            if atom_coordination.get(idx, 0) >= coordination:
                continue
            # ensure we don't duplicate bonds
            if (idx, new_idx) in bonds or (new_idx, idx) in bonds:
                continue
            bonds.append((idx, new_idx))
            atom_coordination[idx] = atom_coordination.get(idx, 0) + 1
            atom_coordination[new_idx] = atom_coordination.get(new_idx, 0) + 1

    # Initialize grid if requested
    if use_grid:
        # cutoff radius for considering neighbors (we only check near cells within this radius)
        cutoff = max(min_separation, float(cutoff_radius_factor) * float(avg_bond_length))
        # choose cell size equal to cutoff so neighbors fall into adjacent cells
        cell_size = cutoff
        # insert initial atom into grid
        ix, iy = int(np.floor(atoms[0][0] / cell_size)), int(np.floor(atoms[0][1] / cell_size))
        grid[(ix, iy)] = [0]

    # --- Network Growth Loop ---
    while len(atoms) < num_atoms and growth_queue:
        parent_idx = growth_queue.popleft()

        need = coordination - atom_coordination.get(parent_idx, 0)
        for _ in range(need):
            if len(atoms) >= num_atoms:
                break

            placed = False
            for attempt in range(max_attempts_per_neighbor):
                total_attempts += 1

                bond_length = np.random.normal(avg_bond_length, bond_length_std_dev)
                angle = np.random.uniform(0, 2 * np.pi)

                px, py = atoms[parent_idx]
                nx = px + bond_length * np.cos(angle)
                ny = py + bond_length * np.sin(angle)

                # Choose neighbor-check strategy: spatial-hash grid preferred when enabled
                if use_grid:
                    # compute cell for candidate
                    cix, ciy = cell_coords_of(nx, ny)
                    # check neighboring cells (adjacent) — sufficient because cell_size >= cutoff
                    min_ok = True
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            cell = (cix + dx, ciy + dy)
                            if cell not in grid:
                                continue
                            for idx in grid[cell]:
                                ax, ay = atoms[idx]
                                if (nx - ax) ** 2 + (ny - ay) ** 2 < min_separation ** 2:
                                    min_ok = False
                                    break
                            if not min_ok:
                                break
                        if not min_ok:
                            break

                    if min_ok:
                        new_idx = len(atoms)
                        atoms.append((nx, ny))
                        bonds.append((parent_idx, new_idx))
                        atom_coordination[parent_idx] = atom_coordination.get(parent_idx, 0) + 1
                        atom_coordination[new_idx] = 1
                        growth_queue.append(new_idx)
                        # insert into grid
                        grid.setdefault((cix, ciy), []).append(new_idx)
                        # connect to nearby atoms (may add more bonds)
                        connect_nearby(new_idx, nx, ny)
                        placed = True
                        if _HAVE_KDTREE:
                            tree_dirty = True
                        break

                    # else candidate invalid; continue attempts

                else:
                    # Use KD-tree when available for faster neighbor queries
                    if _HAVE_KDTREE:
                        if tree is None or tree_dirty:
                            rebuild_tree()
                        if tree is not None:
                            # query the distance to the nearest existing atom
                            d, _ = tree.query([nx, ny], k=1)
                            if d >= min_separation:
                                new_idx = len(atoms)
                                atoms.append((nx, ny))
                                bonds.append((parent_idx, new_idx))
                                atom_coordination[parent_idx] = atom_coordination.get(parent_idx, 0) + 1
                                atom_coordination[new_idx] = 1
                                growth_queue.append(new_idx)
                                placed = True
                                # mark tree for rebuild when enough new points accumulate
                                tree_dirty = True
                                break
                            else:
                                continue
                        # else fall back to numpy

                    # Fallback brute-force distance check (NumPy)
                    coords = np.array(atoms)
                    if coords.size == 0:
                        min_dist_ok = True
                    else:
                        dists = np.hypot(coords[:, 0] - nx, coords[:, 1] - ny)
                        min_dist_ok = np.all(dists >= min_separation)

                    if min_dist_ok:
                        new_idx = len(atoms)
                        atoms.append((nx, ny))
                        bonds.append((parent_idx, new_idx))
                        atom_coordination[parent_idx] = atom_coordination.get(parent_idx, 0) + 1
                        atom_coordination[new_idx] = 1
                        growth_queue.append(new_idx)
                        # connect to nearby atoms (may add more bonds)
                        connect_nearby(new_idx, nx, ny)
                        placed = True
                        if _HAVE_KDTREE:
                            tree_dirty = True
                        break

            # If we couldn't place a neighbor, stop trying this parent for now
            if not placed:
                parent_failures[parent_idx] = parent_failures.get(parent_idx, 0) + 1
                # leave parent with fewer bonds; maybe later placements from other nodes help
                break
            else:
                # successful placement -> reset failure count for this parent
                if parent_idx in parent_failures:
                    parent_failures[parent_idx] = 0

        # Requeue parent if it still needs neighbors and we didn't exhaust attempts
        if atom_coordination.get(parent_idx, 0) < coordination:
            # avoid tight infinite loops: only requeue if there remains capacity
            if len(atoms) < num_atoms:
                growth_queue.append(parent_idx)

        # Progress reporting
        if report_every and len(atoms) % report_every == 0:
            print(f"Generated {len(atoms)} / {num_atoms} atoms (attempts: {total_attempts})")

        # detect long stalls: no new atoms over many iterations
        if len(atoms) == last_atoms_count:
            no_progress_counter += 1
        else:
            last_atoms_count = len(atoms)
            no_progress_counter = 0

        if no_progress_counter > no_progress_limit:
            print("No progress for a long time; stopping early.")
            break

        # Periodically rebuild tree if using it
        if _HAVE_KDTREE and tree_dirty and len(atoms) % rebuild_every == 0:
            rebuild_tree()

        # Safety stop: if we've made enormous number of attempts without progress, break
        if total_attempts > max(1000000, num_atoms * max_attempts_per_neighbor * 10):
            print("Reached attempt limit; stopping early.")
            break

        # Drop parents that repeatedly fail placement to avoid cycling forever
        # Remove them from future consideration if they exceed failure limit
        if parent_failures.get(parent_idx, 0) > max_parent_failures:
            # don't requeue this parent
            continue

    return atoms, bonds

def draw_amorphous_network(atoms, bonds, atom_radius=0.1, cmap_name=None, out=None, show=False, draw_bonds=True):
    """Draws the generated atomic network.

    If cmap_name is specified, atoms are colored by their degree (number of bonds).
    The function crops the view to a centered square (keeps your square-cropping intention).
    """
    if not atoms:
        raise ValueError("No atoms to draw")

    fig, ax = plt.subplots(figsize=(8, 8), dpi=300)

    # Draw bonds as thin lines
    if draw_bonds and bonds:
        for start_idx, end_idx in bonds:
            # defensive: skip invalid bond indices
            if start_idx >= len(atoms) or end_idx >= len(atoms):
                continue
            x_vals = [atoms[start_idx][0], atoms[end_idx][0]]
            y_vals = [atoms[start_idx][1], atoms[end_idx][1]]
            ax.plot(x_vals, y_vals, color='gray', linewidth=0.5, zorder=1)

    # Degree (number of bonds) per atom for coloring
    degree = [0] * len(atoms)
    for a, b in bonds:
        if 0 <= a < len(atoms):
            degree[a] += 1
        if 0 <= b < len(atoms):
            degree[b] += 1

    xs = np.array([x for x, y in atoms])
    ys = np.array([y for x, y in atoms])

    # Choose coloring
    if cmap_name:
        try:
            cmap = cm.get_cmap(cmap_name)
        except Exception:
            cmap = cm.get_cmap('viridis')
        norm = mcolors.Normalize(vmin=min(degree) if degree else 0, vmax=max(degree) if degree else 1)
        colors = [cmap(norm(d)) for d in degree]
    else:
        colors = ["#450779"] * len(atoms)

    # Draw atoms as filled circles using scatter for performance
    ax.scatter(xs, ys, s=(atom_radius * 1000), c=colors, edgecolors='none', zorder=2)

    # Square crop: compute extents, then expand the smaller axis to make a square view
    x_min, x_max = xs.min(), xs.max()
    y_min, y_max = ys.min(), ys.max()
    x_range = x_max - x_min
    y_range = y_max - y_min
    side = max(x_range, y_range)
    # center
    cx = (x_max + x_min) / 2.0
    cy = (y_max + y_min) / 2.0
    padding = max(1.0, atom_radius * 5)
    half = side / 2.0 + padding
    ax.set_xlim(cx - half, cx + half)
    ax.set_ylim(cy - half, cy + half)

    ax.set_aspect('equal', adjustable='box')
    ax.axis('off')
    plt.title(f'2D Amorphous Network ({len(atoms)} atoms)')
    plt.tight_layout()

    if out:
        plt.savefig(out)
        print(f"Saved image to {out}")
    if show:
        plt.show()


def relax_positions(atoms, bonds, avg_bond_length=1.0,
                    steps=100, k_spring=0.2, repel_k=0.05, dt=0.1,
                    min_separation_factor=0.8, anneal=False, temp_start=0.1, temp_end=0.0,
                    use_kdtree=_HAVE_KDTREE):
    """Simple relaxation: springs on bonds + short-range repulsion.

    atoms: list of (x,y)
    bonds: list of (i,j)
    Returns new list of atom positions.
    """
    if not atoms:
        return atoms

    pos = np.array(atoms, dtype=float)
    n = len(pos)
    min_sep = avg_bond_length * min_separation_factor

    # precompute bond pairs
    bonds_arr = np.array(bonds, dtype=int) if bonds else np.zeros((0, 2), dtype=int)

    # temperature schedule
    if anneal:
        temps = np.linspace(temp_start, temp_end, steps)
    else:
        temps = np.zeros(steps)

    # use KD-tree for neighbor searches in repulsion if available
    for step in range(steps):
        forces = np.zeros_like(pos)

        # spring forces for bonds
        for a, b in bonds_arr:
            if a >= n or b >= n:
                continue
            vec = pos[b] - pos[a]
            dist = np.hypot(vec[0], vec[1])
            if dist == 0:
                # tiny random displacement to break symmetry
                vec = np.random.randn(2) * 1e-6
                dist = np.hypot(vec[0], vec[1])
            # Hooke's law: spring pulls atoms toward equilibrium length
            # F_on_a = +k * (dist - target) * unit_vec
            target = avg_bond_length
            f = k_spring * (dist - target)
            fx, fy = f * (vec / dist)
            forces[a] += np.array([fx, fy])
            forces[b] -= np.array([fx, fy])

        # short-range repulsion to remove branches and overlaps
        # find neighbors within 2*min_sep
        repulse_r = 2.0 * min_sep
        if use_kdtree and _HAVE_KDTREE and n > 0:
            tree = KDTree(pos)
            groups = tree.query_ball_tree(tree, r=repulse_r)
            for i, neighbors in enumerate(groups):
                for j in neighbors:
                    if j <= i:
                        continue
                    vec = pos[j] - pos[i]
                    dist2 = vec[0] * vec[0] + vec[1] * vec[1]
                    if dist2 == 0:
                        # small jitter
                        vec = np.random.randn(2) * 1e-6
                        dist2 = vec[0] * vec[0] + vec[1] * vec[1]
                    dist = np.sqrt(dist2)
                    if dist < min_sep:
                        # repulsive inverse-square force magnitude
                        mag = repel_k * (min_sep - dist) / (dist + 1e-6)
                        fvec = mag * (vec / dist)
                        forces[i] -= fvec
                        forces[j] += fvec
        else:
            # brute force pairwise check (slow for large n)
            for i in range(n):
                for j in range(i + 1, n):
                    vec = pos[j] - pos[i]
                    dist2 = vec[0] * vec[0] + vec[1] * vec[1]
                    if dist2 == 0:
                        vec = np.random.randn(2) * 1e-6
                        dist2 = vec[0] * vec[0] + vec[1] * vec[1]
                    dist = np.sqrt(dist2)
                    if dist < min_sep:
                        mag = repel_k * (min_sep - dist) / (dist + 1e-6)
                        fvec = mag * (vec / dist)
                        forces[i] -= fvec
                        forces[j] += fvec

        # integrate (overdamped) with optional temperature noise
        temp = temps[step]
        noise = np.random.randn(*pos.shape) * temp
        disp = dt * forces + noise
        # cap max displacement per step to avoid atoms jumping and agglomerating
        max_disp = 0.3 * avg_bond_length
        norms = np.linalg.norm(disp, axis=1)
        too_big = norms > max_disp
        if np.any(too_big):
            disp[too_big] = disp[too_big] * (max_disp / norms[too_big])[:, None]
        pos += disp

    return [tuple(p) for p in pos]


def degree_stats(bonds, num_atoms):
    deg = [0] * num_atoms
    for a, b in bonds:
        if a < num_atoms and b < num_atoms:
            deg[a] += 1
            deg[b] += 1
    return {
        'min': min(deg) if deg else 0,
        'max': max(deg) if deg else 0,
        'mean': sum(deg) / len(deg) if deg else 0,
    }


def main():
    parser = argparse.ArgumentParser(description='Generate and draw 2D amorphous networks')
    parser.add_argument('--atoms', type=int, default=100, help='Number of atoms to generate')
    parser.add_argument('--bondlen', type=float, default=0.9, help='Average bond length')
    parser.add_argument('--coord', type=int, default=3, help='Target coordination per atom')
    parser.add_argument('--seed', type=int, default=None, help='RNG seed (optional)')
    parser.add_argument('--out', type=str, default='amorphous_network.png', help='Output image filename')
    parser.add_argument('--atom-radius', type=float, default=0.12, help='Atom draw radius')
    parser.add_argument('--cmap', type=str, default=None, help='Matplotlib colormap name (optional)')
    parser.add_argument('--show', action='store_true', help='Show plot interactively')
    parser.add_argument('--draw-bonds', action='store_true', help='Draw bonds between atoms')
    parser.add_argument('--relax', action='store_true', help='Run relaxation/annealing after generation')
    parser.add_argument('--relax-steps', type=int, default=100, help='Relaxation steps')
    parser.add_argument('--relax-k', type=float, default=0.2, help='Spring constant for relaxation')
    parser.add_argument('--relax-repel', type=float, default=0.05, help='Repulsion strength for relaxation')
    parser.add_argument('--relax-dt', type=float, default=0.1, help='Integration timestep for relaxation')
    parser.add_argument('--anneal', action='store_true', help='Enable simulated annealing during relaxation')
    args = parser.parse_args()

    t0 = time.time()
    atoms, bonds = generate_amorphous_network(num_atoms=args.atoms,
                                             avg_bond_length=args.bondlen,
                                             coordination=args.coord,
                                             seed=args.seed,
                                             report_every=max(1, args.atoms // 10))
    t1 = time.time()
    print(f"Generated {len(atoms)} atoms and {len(bonds)} bonds in {t1 - t0:.2f}s")
    stats = degree_stats(bonds, len(atoms))
    print(f"Degree stats: min={stats['min']}, max={stats['max']}, mean={stats['mean']:.2f}")

    # optional relaxation / annealing
    if args.relax:
        print("Running relaxation...")
        atoms = relax_positions(atoms, bonds, avg_bond_length=args.bondlen,
                                steps=args.relax_steps, k_spring=args.relax_k,
                                repel_k=args.relax_repel, dt=args.relax_dt,
                                min_separation_factor=0.8, anneal=args.anneal)

    # draw and save
    draw_amorphous_network(atoms, bonds, atom_radius=args.atom_radius, cmap_name=args.cmap, out=args.out, show=args.show, draw_bonds=args.draw_bonds)


if __name__ == '__main__':
    main()