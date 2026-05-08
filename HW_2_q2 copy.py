from functions import *

def find_n_d(d, n_d):
    S_ut = 120e3 # psi
    units = "imperial"
    finish = "machined"
    loading = "bending-rotating"

    q = 0.88
    K_t = 1.68
    M = 2.5e3 * 12 # in-lb
    c = d/2
    I = find_I(shape="circle", d=d)

    r = d/10
    K_f = find_K_f(K_t, r, S_ut, units, loading, q)
    print("K_f:", K_f)

    sig_a = K_f * M * c / I
    print("sig_a (ksi):", sig_a/1e3)
    
    S_e = find_S_e(S_ut, units=units, finish=finish, d=d, loading=loading)
    print("S_e (ksi):", S_e/1e3)
    
    n_d = S_e / sig_a
    print("n_d:", n_d)

    return n_d
    
n_d_target = 1.6
n_d = 1.7
d = 2 # inches
i = 0

while abs(n_d - n_d_target) > 0.001 and i < 10000:
    n_d = find_n_d(d, n_d)
    if n_d < n_d_target:
        d += 0.01
    else:
        d -= 0.01
    i += 1
    print("\n")
    if i>9999:
        print("Warning: Maximum iterations reached. Result may not be accurate.\n")

find_n_d(d, n_d)

print("Optimal diameter (inches):", d)
print("Optimal n_d:", n_d)

d = convert_to_pref_size(d, units="imperial")
n_d = find_n_d(d, n_d)
print("Preferred diameter (inches):", d)
print("n_d with preferred diameter:", n_d)