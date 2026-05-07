from functions import *

S_ut = 120e3 # psi
units = "imperial"
n_d = 1.6
finish = "machined"
loading = "bending-rotating"
d = 2 # inches

K_tA = 2.1
K_tB = 1.75
r_A = d/10
r_B = d/5
K_fA = find_K_f(K_tA, r_A, S_ut, units, loading)
K_fB = find_K_f(K_tB, r_B, S_ut, units, loading)
print("K_fA:", K_fA)
print("K_fB:", K_fB)

M_A = 30e3 # in-lb
M_B = 7.5e3 # in-lb
c = d/2 # inches
I = np.pi*d**4/64 # inches^4
sig_A = K_fA*M_A*c/I
sig_B = K_fB*M_B*c/I
print("sig_A (ksi):", sig_A/1e3)
print("sig_B (ksi):", sig_B/1e3)

S_e = find_S_e(S_ut, units=units, finish=finish, d=d, loading=loading)
print("S_e (ksi):", S_e/1e3)

sig_a = sig_A 
sig_m = 0 

n_f = 1/(sig_a/S_e + sig_m/S_ut)
print("n_f:", n_f)
