import numpy as np
import matplotlib.pyplot as plt

# -----------------------------
# Geometry (inches)
# -----------------------------
x_positions = np.array([0, 9, 18, 21])  # O, A, B, C

# -----------------------------
# Forces (lbf)
# -----------------------------
sqrt2 = np.sqrt(2)

# Y-direction forces (XY plane bending)
forces_y = np.array([
    -181.8,           # O_y
    225 * sqrt2,      # A_y
    0,                # B_y
    -136.4            # C_y
])

# Z-direction forces (XZ plane bending)
forces_z = np.array([
    107.5,           # O_z
    -225 * sqrt2,     # A_z
    520,              # B_z
    -309.3             # C_z
])

# -----------------------------
# Create fine x grid
# -----------------------------
x = np.linspace(0, 21, 500)

# -----------------------------
# Shear and Moment Functions
# -----------------------------
def shear_force(x, positions, forces):
    V = np.zeros_like(x)
    for pos, F in zip(positions, forces):
        V += F * (x >= pos)
    V[0] = 0 # hack
    return V

def bending_moment(x, positions, forces):
    M = np.zeros_like(x)
    for pos, F in zip(positions, forces):
        M += F * (x - pos) * (x >= pos)
    return M

# -----------------------------
# Compute diagrams
# -----------------------------
V_y = shear_force(x, x_positions, forces_y)
M_y = bending_moment(x, x_positions, forces_y)

V_z = shear_force(x, x_positions, forces_z)
M_z = bending_moment(x, x_positions, forces_z)

# -----------------------------
# Plotting
# -----------------------------
fig, axs = plt.subplots(2, 2, figsize=(12, 8))

# ---- Shear XY ----
axs[0, 0].plot(x, V_y)
axs[0, 0].set_title("Shear Force Diagram (XY Plane)")
axs[0, 0].set_xlabel("x (in)")
axs[0, 0].set_ylabel("V_y (lbf)")
axs[0, 0].grid()

# ---- Moment XY ----
axs[1, 0].plot(x, M_y)
axs[1, 0].set_title("Bending Moment Diagram (XY Plane)")
axs[1, 0].set_xlabel("x (in)")
axs[1, 0].set_ylabel("M_y (in-lbf)")
axs[1, 0].grid()

# ---- Shear XZ ----
axs[0, 1].plot(x, V_z)
axs[0, 1].set_title("Shear Force Diagram (XZ Plane)")
axs[0, 1].set_xlabel("x (in)")
axs[0, 1].set_ylabel("V_z (lbf)")
axs[0, 1].grid()

# ---- Moment XZ ----
axs[1, 1].plot(x, M_z)
axs[1, 1].set_title("Bending Moment Diagram (XZ Plane)")
axs[1, 1].set_xlabel("x (in)")
axs[1, 1].set_ylabel("M_z (in-lbf)")
axs[1, 1].grid()

plt.tight_layout()
plt.show()

M_resultant = np.sqrt(M_y**2 + M_z**2)

max_index = np.argmax(M_resultant)
x_max = x[max_index]
M_max = M_resultant[max_index]

print(f"Max moment = {M_max:.2f} in-lbf at x = {x_max:.2f} in")

plt.figure()
plt.plot(x, M_resultant)
plt.title("Resultant Bending Moment")
plt.xlabel("x (in)")
plt.ylabel("M (in-lbf)")
plt.grid()
plt.show()