import numpy as np

def find_f(S_ut, units="metric"):
    # equation 6-11
    if units == "metric":
        S_ut /= 1e6
        if 500 > S_ut or S_ut > 1400:
            #print("Defaulting to f = 0.9 for S_ut outside the range of 500 MPa to 1400 MPa.")
            return 0.9
        return 1.06 - 4.1e-4*S_ut + 1.5e-7*S_ut**2
    elif units == "imperial":
        S_ut /= 1000 
        if 70 > S_ut or S_ut > 200:
            #print("Defaulting to f = 0.9 for S_ut outside the range of 70 ksi to 200 ksi.")
            return 0.9
        return 1.06 - 2.8e-3*S_ut + 6.9e-6*S_ut**2
    else:
        raise ValueError("Invalid units. Use 'metric' or 'imperial'.")

def find_S_e_pr(S_ut):
    return S_ut/2

def find_a(S_ut, units="metric"):
    # equation 6-13
    f = find_f(S_ut, units)
    S_e_pr = find_S_e_pr(S_ut)
    return (f*S_ut)**2/S_e_pr

def find_b(S_ut, units="metric"):
    # equation 6-14
    f = find_f(S_ut, units)
    S_e_pr = find_S_e_pr(S_ut)
    return -1/3*np.log10(f*S_ut/S_e_pr)

def find_expected_life(S_ar, S_ut, units="metric"):
    # equation 6-15
    a = find_a(S_ut, units)
    b = find_b(S_ut, units)
    if S_ar < find_S_e_pr(S_ut):
        return np.inf
    if S_ar > S_ut:
        return 0
    return (S_ar/a)**(1/b)

def find_S_f(N, S_ut, units="metric"):
    # equation 6-12
    a = find_a(S_ut, units)
    b = find_b(S_ut, units)
    S_f = a*N**b
    if S_f > S_ut:
        return S_ut
    S_e_pr = find_S_e_pr(S_ut)
    if S_f < S_e_pr:
        return S_e_pr
    return S_f

def convert_psi_to_Pa(x):
    return 6894.744825494*x

def cycles_left(s_i, n_i, S_ar, S_ut, units="metric"):
    # equation 6-68
    if len(s_i) != len(n_i):
        raise ValueError("s_i and n_i must have the same length.")
    C = 1
    for s, n in zip(s_i, n_i):
        C -= n / find_expected_life(s, S_ut, units)
    N = find_expected_life(S_ar, S_ut, units)
    return C * N

def find_k_a(S_ut, units="metric", finish = None):
    # table 6-2
    if units == "imperial":
        S_ut = S_ut / 1e3
        table = {
            "ground": (1.21, -0.067),
            "machined": (2.00, -0.217),
            "cold-drawn": (2.00, -0.217),
            "hot-rolled": (11.0, -0.650),
            "as-forged": (12.7, -0.758),
            "polished": (1, 0),
        }
    elif units == "metric":
        S_ut = S_ut / 1e6
        table = {
            "ground": (1.38, -0.067),
            "machined": (3.04, -0.217),
            "cold-drawn": (3.04, -0.217),
            "hot-rolled": (38.6, -0.650),
            "as-forged": (54.9, -0.758),
            "polished": (1, 0),
        }
    else:
        raise ValueError("Invalid units. Use 'metric' or 'imperial'.")

    if finish not in table:
        raise ValueError("Invalid finish. Use 'ground', 'machined', 'cold-drawn', 'hot-rolled', 'as-forged', or 'polished'.")

    a, b = table[finish]
    k_a = a * S_ut**b
    if k_a > 1:
        return 1
    return k_a

def find_k_b(d, units="metric", loading="bending-rotating"):
    if loading == "bending":
        # equation 6-23
        d *= 0.37
    if loading == "bending-rectangular":
        # equation 6-24
        d = 0.808*d**0.5
    d /= 25.4/1e3 if units == "metric" else 1
    if loading in ["mixed", "axial"] or d < 0.3:
        return 1
    elif d <= 2:
        k_b = 0.879*d**(-0.107)
        k_b = (d/0.3)**(-0.107)
    elif d <= 10:
        k_b = 0.91*d**(-0.157)
    else:
        raise ValueError("Diameter too large for k_b calculation.")
    if k_b > 1:
        return 1
    return k_b

def find_k_c(loading):
    if loading == "axial":
        return 0.85
    elif loading == "torsion":
        return 0.59
    else:
        return 1

def find_S_e(S_ut, *, units = "metric", k_i = {}, finish = None, d = None, loading = None, T = None, reliability = None):
    if "k_a" not in k_i and finish not in ["machined", "cold-drawn", "ground", "hot-rolled", "as-forged", "polished"]:
        k_i["k_a"] = 1
        print("Refer to figure 6-24 to specify a k_a value. S_ut = {:.2e} {}. Defaulting to k_a = 1.".format(S_ut, units))
    elif finish in ["machined", "cold-drawn", "ground", "hot-rolled", "as-forged", "polished"]:
        k_i["k_a"] = find_k_a(S_ut, units, finish)
    
    if "k_b" not in k_i and d is not None and loading is not None:
        k_i["k_b"] = find_k_b(d, units, loading)
    else:
        print("Define a diameter and loading to specify a k_b value. Defaulting to k_b = 1.")
        k_i["k_b"] = 1
    
    if "k_c" not in k_i and loading is not None:
        k_i["k_c"] = find_k_c(loading)
    else:
        print("Define a loading to specify a k_c value. Defaulting to k_c = 1.")
        k_i["k_c"] = 1
    
    if "k_d" not in k_i and T is not None:
        # not going to implement this rn
        # use equation 6-26
        print("k_d not implemented. Defaulting to k_d = 1.")
        k_i["k_d"] = 1
    else:
        print("Define a temperature to specify a k_d value. Defaulting to k_d = 1.")
        k_i["k_d"] = 1
    
    if "k_e" not in k_i and reliability is not None:
        # not going to implement this rn
        # use table 6-4
        # 99.999% -> 0.659
        print("k_e not implemented. Defaulting to k_e = 1.")
        k_i["k_e"] = 1
    else:
        print("Define a reliability to specify a k_e value. Defaulting to k_e = 1.")
        k_i["k_e"] = 1

    for key in ["k_a", "k_b", "k_c", "k_d", "k_e"]:
        print(f"{key}: {k_i[key]}")

    # equation 6-17
    return k_i["k_a"] * k_i["k_b"] * k_i["k_c"] * k_i["k_d"] * k_i["k_e"] * find_S_e_pr(S_ut)

def find_q(r, S_ut, units = "metric", loading = None):
    # equations 6-33, 6-35, 6-36
    if loading == "torsion":
        if units == "metric":
            S_ut /= 1e6
            sqrt_a = 0.958 - 1.83e-3*S_ut + 1.43e-6*S_ut**2 - 4.11e-10*S_ut**3
        elif units == "imperial":
            S_ut /= 1000
            sqrt_a = 0.19 - 2.51e-3*S_ut + 1.35e-5*S_ut**2 - 2.67e-8*S_ut**3
        else:
            raise ValueError("Invalid units. Use 'metric' or 'imperial'.")
    else:
        if units == "metric":
            S_ut /= 1e6
            sqrt_a = 1.24 - 2.25e-3*S_ut + 1.6e-6*S_ut**2 - 4.11e-10*S_ut**3
        elif units == "imperial":
            S_ut /= 1000
            sqrt_a = 0.246 - 3.08e-3*S_ut + 1.51e-5*S_ut**2 - 2.67e-8*S_ut**3
        else:
            raise ValueError("Invalid units. Use 'metric' or 'imperial'.")
        
    q = 1/(1+sqrt_a/np.sqrt(r))
    print("q:", q)
    if q < 0.2:
        return 0.2
    return q

def find_K_f(K_t, r, S_ut, units = "metric", loading = None):
    # equation 6-32
    q = find_q(r, S_ut, units, loading)
    return 1 + q*(K_t - 1)
    
