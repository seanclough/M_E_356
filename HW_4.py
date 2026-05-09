import numpy as np
import matplotlib.pyplot as plt
from functions import *

T_A = 3000 # lbf-in
d_p = 6 # in
F = T_A / np.cos(20 * np.pi / 180) * 2/d_p
print(f"F = {F:.2f} lbf")

R_C = 1/10 * 14 * F
print(f"R_C = {R_C:.2f} lbf")
R_B = F - R_C
print(f"R_B = {R_B:.2f} lbf")

loc = np.array([0, 10, 14])
forces = np.array([R_B, R_C, -F])
x, V, M = plot_shear_and_moment(loc, forces, units="imperial", zero = True, plotting=False)

n_d = 2.5
K_f = 1.8
K_fs = 1.3
S_y = 60e3 # psi
S_ut = 80e3 # psi
loading = "bending-rotating"
finish = "machined"

max_pos = np.argmax(np.abs(M))
M_max = M[max_pos]

def find_n_f_and_n_y(d, printing=True):
    S_e = find_S_e(S_ut, units="imperial", loading=loading, finish=finish, d=d, printing=printing)

    r = d/2
    sig = M_max * r / find_I_circle(d)
    tau = T_A * r / find_J_circle(d)

    sig_eff = find_sig_eff(sig, tau, K_f, K_fs)
    sig_a = sig_eff
    sig_m = 0

    n_f = find_n_f(sig_a, sig_m, S_e, S_ut)
    n_y = find_n_y(sig_a, sig_m, S_y)
    return n_f, n_y

d_start = 0.5 # in
n_d = 2.5
for n in ["n_f", "n_y"]:
    d = d_start
    n_current = 0
    i = 0
    while (n_current - n_d > 0.005 or n_d - n_current > 0) and i < 10000: # don't want n_current to be less than n_d
        n_f, n_y = find_n_f_and_n_y(d, printing=False)
        n_current = n_f if n == "n_f" else n_y
        if n_current < n_d:
            d += 0.001
        else:
            d -= 0.001
        i += 1
        if i > 9999:
            print("Failed to converge after 10,000 iterations.")
    find_n_f_and_n_y(d, printing=True)
    print(f"Optimal diameter for {n}: {d:.3f} inches with n = {n_current:.3f}")
    d_pref = convert_to_pref_size(d, units="imperial")
    print(f"Preferred diameter for {n}: {d_pref:.2f} inches")


