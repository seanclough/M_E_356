import numpy as np
import matplotlib.pyplot as plt

from functions import *

# def find_f(S_ut, units="metric"):
#     # equation 6-11
#     if units == "metric":
#         S_ut /= 1e6
#         if 500 > S_ut or S_ut > 1400:
#             #print("Defaulting to f = 0.9 for S_ut outside the range of 500 MPa to 1400 MPa.")
#             return 0.9
#         return 1.06 - 4.1e-4*S_ut + 1.5e-7*S_ut**2
#     elif units == "imperial":
#         S_ut /= 1000 
#         if 70 > S_ut or S_ut > 200:
#             #print("Defaulting to f = 0.9 for S_ut outside the range of 70 ksi to 200 ksi.")
#             return 0.9
#         return 1.06 - 2.8e-3*S_ut + 6.9e-6*S_ut**2
#     else:
#         raise ValueError("Invalid units. Use 'metric' or 'imperial'.")

# def find_S_e_pr(S_ut):
#     return S_ut/2

# def find_a(S_ut, units="metric"):
#     # equation 6-13
#     f = find_f(S_ut, units)
#     S_e_pr = find_S_e_pr(S_ut)
#     return (f*S_ut)**2/S_e_pr

# def find_b(S_ut, units="metric"):
#     # equation 6-14
#     f = find_f(S_ut, units)
#     S_e_pr = find_S_e_pr(S_ut)
#     return -1/3*np.log10(f*S_ut/S_e_pr)

S_ut = 53e3

print("find_f(S_ut):", find_f(S_ut, "imperial"))

a = find_a(S_ut, "imperial")
b = find_b(S_ut, "imperial")

print("find_a(S_ut):", a)
print("find_b(S_ut):", b)

# Create S-N plot
# N = np.logspace(3, 6, 1000)  # N from 1e3 to 1e6
# S_f = a * N**b

# plt.figure(figsize=(10, 6))
# plt.loglog(N, S_f/1e6, 'b-', linewidth=2, label=f'$S_f = {a/1e6:.3e} N^{{{b:.3f}}}$')
# plt.xlabel('Number of Cycles (N)', fontsize=12)
# plt.ylabel('Fatigue Strength (S_f) [MPa]', fontsize=12)
# plt.title('S-N Curve', fontsize=14)
# plt.legend(fontsize=11, loc='best')
# plt.grid(True, which='both', alpha=0.3)
# plt.tight_layout()
# plt.show()

# def find_expected_life(S_ar, S_ut, units="metric"):
#     # equation 6-15
#     a = find_a(S_ut, units)
#     b = find_b(S_ut, units)
#     if S_ar < find_S_e_pr(S_ut):
#         return np.inf
#     if S_ar > S_ut:
#         return 0
#     return (S_ar/a)**(1/b)

# def find_S_f(N, S_ut, units="metric"):
#     # equation 6-12
#     a = find_a(S_ut, units)
#     b = find_b(S_ut, units)
#     S_f = a*N**b
#     if S_f > S_ut:
#         return S_ut
#     S_e_pr = find_S_e_pr(S_ut)
#     if S_f < S_e_pr:
#         return S_e_pr
#     return S_f

# def convert_psi_to_Pa(x):
#     return 6894.744825494*x

print("find_expected_life((30e3), S_ut):", find_expected_life(30e3, S_ut, "imperial"))
print("find_expected_life((20e3), S_ut):", find_expected_life(20e3, S_ut, "imperial"))
print("find_expected_life((60e3), S_ut):", find_expected_life(60e3, S_ut, "imperial"))

print("find_S_f(2e4, S_ut)/1e6:", find_S_f(2e4, S_ut, "imperial"))
print("find_S_f(2e8, S_ut)/1e6:", find_S_f(2e8, S_ut, "imperial"))

# def cycles_left(s_i, n_i, S_ar, S_ut, units="metric"):
#     # equation 6-68
#     if len(s_i) != len(n_i):
#         raise ValueError("s_i and n_i must have the same length.")
#     C = 1
#     for s, n in zip(s_i, n_i):
#         C -= n / find_expected_life(s, S_ut, units) 
#     N = find_expected_life(S_ar, S_ut, units)
#     return C * N

s_i = [40e3, 35e3]
n_i = [3e3, 15e3]
S_ar = 30e3
print("cycles_left(s_i, n_i, S_ar, S_ut):", cycles_left(s_i, n_i, S_ar, S_ut, "imperial"))
