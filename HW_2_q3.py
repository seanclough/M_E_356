from functions import *

S_ut = 340e6 # Pa
units = "metric"
finish = "hot-rolled"
loading = "mixed"
d = 20e-3 # meters

K_t = 1.7
K_ts = 1.6
q_t = 0.9
q_ts = 1
K_f = 1 + q_t*(K_t - 1)
K_fs = 1 + q_ts*(K_ts - 1)
print("K_f:", K_f)
print("K_fs:", K_fs)

S_e = find_S_e(S_ut, units=units, finish=finish, d=d, loading=loading)
print("S_e (MPa):", S_e/1e6)

M_a = 0 # N-m
M_m = 100 # N-m
T_a = (2-0.5)*25 # N-m
T_m = (2+0.5)*25 # N-m
print("M_a (N-m):", M_a)
print("M_m (N-m):", M_m)
print("T_a (N-m):", T_a)
print("T_m (N-m):", T_m)

sig_factor = K_f*32/(np.pi*d**3)
tau_factor = K_fs*16/(np.pi*d**3)
sig_a = sig_factor*M_a
sig_m = sig_factor*M_m
tau_a = tau_factor*T_a
tau_m = tau_factor*T_m
print("sig_a (MPa):", sig_a/1e6)
print("sig_m (MPa):", sig_m/1e6)
print("tau_a (MPa):", tau_a/1e6)
print("tau_m (MPa):", tau_m/1e6)

sig_a_pr = np.sqrt((sig_a)**2 + 3*(tau_a)**2)
sig_m_pr = np.sqrt((sig_m)**2 + 3*(tau_m)**2)
print("sig_a' (MPa):", sig_a_pr/1e6)
print("sig_m' (MPa):", sig_m_pr/1e6)

n_f = 1/(sig_a_pr/S_e + sig_m_pr/S_ut)
print("n_f:", n_f)

S_y = 180e6 # Pa
n_y = S_y/(sig_a_pr + abs(sig_m_pr))
print("n_y:", n_y)
