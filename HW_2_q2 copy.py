from functions import *

S_ut = 120e3 # psi
units = "imperial"
n_d = 1.6
finish = "machined"
loading = "bending-rotating"
d = 2 # inches

K_t = 1.9
K_ts = 1.45
r = d/10
K_f = find_K_f(K_t, r, S_ut, units, loading)
K_fs = find_K_f(K_ts, r, S_ut, units, "torsion")
print("K_f:", K_f)
print("K_fs:", K_fs)

S_e = find_S_e(S_ut, units=units, finish=finish, d=d, loading=loading)
print("S_e (ksi):", S_e/1e3)

M_a = 45e3 # in-lb
M_m = 0
T_a = 0
T_m = 15e3 # in-lb

A = np.sqrt(4*(K_f*M_a)**2 + 3*(K_fs*T_a)**2)
B = np.sqrt(4*(K_f*M_m)**2 + 3*(K_fs*T_m)**2)
print("A (kip-in):", A/1e3)
print("B (kip-in):", B/1e3)

d_ = (16*n_d/np.pi*(A/S_e+B/S_ut))**(1/3)
print("Required diameter (inches):", d_)
