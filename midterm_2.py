import numpy as np
from functions import *

loading = "bending"
finish = "machined"
K_t = 1.8
q = 0.92
S_ut = 295e6
S_y = 245e6
n_d = 2
d = 0.1

S_e = find_S_e(S_ut, units="metric", finish=finish, d=d, loading=loading)
print("S_e (MPa):", S_e/1e6)

sig_a = 1.01859e7
sig_m = 5.09296e7

K_f = find_K_f(K_t, r=None, S_ut=S_ut, units="metric", loading=loading, q=q)
print("K_f:", K_f)

sig_a_pr = sig_a * K_f
sig_m_pr = sig_m * K_f
print("sig_a' (MPa):", sig_a_pr/1e6)
print("sig_m' (MPa):", sig_m_pr/1e6)

n_f = find_n_f(sig_a_pr, sig_m_pr, S_e, S_ut)
print("n_f:", n_f)

n_y = find_n_y(sig_a_pr, sig_m_pr, S_y)
print("n_y:", n_y)

S_f_10e3 = find_S_f(10e3, S_ut, units="metric")
S_f_50e3 = find_S_f(50e3, S_ut, units="metric")
S_f_100e3 = find_S_f(100e3, S_ut, units="metric")
s_i = [S_f_100e3, S_f_10e3]
n_i = [50e3, 3e3]
N_1 = cycles_left(s_i, n_i, S_f_50e3, S_ut, units="metric")
N_2 = cycles_left(s_i, n_i, S_e-0.001, S_ut, units="metric")
print("S_f at 10k cycles (MPa):", S_f_10e3/1e6)
print("S_f at 50k cycles (MPa):", S_f_50e3/1e6)
print("S_f at 100k cycles (MPa):", S_f_100e3/1e6)
print("S_e (MPa):", S_e/1e6)
print("N_1:", N_1)
print("N_2:", N_2)
