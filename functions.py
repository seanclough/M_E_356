import numpy as np

def find_f(S_ut, units="metric"):
    # equation 6-11
    # f defines the S-N diagram; S_f(10^3) = f*S_ut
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

def find_S_e_pr(S_ut, units="metric"):
    # equation 6-10
    if units == "metric" and S_ut > 1400e6:
        print("Defaulting to S_e' = 700 MPa for S_ut above 1400 MPa.")
        return 700e6
    elif units == "imperial" and S_ut > 200e3:
        print("Defaulting to S_e' = 100 ksi for S_ut above 200 ksi.")
        return 100e3
    return 0.5*S_ut

def find_a(S_ut, units="metric"):
    # equation 6-13
    f = find_f(S_ut, units)
    S_e_pr = find_S_e_pr(S_ut, units)
    return (f*S_ut)**2/S_e_pr

def find_b(S_ut, units="metric"):
    # equation 6-14
    f = find_f(S_ut, units)
    S_e_pr = find_S_e_pr(S_ut, units)
    return -1/3*np.log10(f*S_ut/S_e_pr)

def find_expected_life(S_ar, S_ut, units="metric"):
    # equation 6-15
    # S_ar is the alternating stress amplitude
    a = find_a(S_ut, units)
    b = find_b(S_ut, units)
    if S_ar < find_S_e_pr(S_ut, units):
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
    S_e_pr = find_S_e_pr(S_ut, units)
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

def find_damage(s_i, n_i, S_ut, units="metric"):
    # equation 6-69
    damage = 0
    for s, n in zip(s_i, n_i):
        damage += n / find_expected_life(s, S_ut, units)
    return damage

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
    if loading in ["axial"] or d < 0.3:
        return 1
    if loading == "mixed":
        print("The textbook says to use the lowest k_b value so...figure it out. Input it as k_i = {'k_b': value}")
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
    
def find_k_d(T, units="metric"):
    # equation 6-26
    # use celsius or fahrenheit
    if units == "imperial":
        return 0.98 + 3.5e-4*T - 6.3e-7*T**2
    elif units == "metric":
        return 0.99 + 5.9e-4*T - 2.1e-6*T**2
    else:
        raise ValueError("Invalid units. Use 'metric' or 'imperial'.")

def find_k_e(reliability):
    # Table 6-4
    table = [[50, 90, 95, 99, 99.9, 99.99, 99.999], [1, 0.897, 0.868, 0.814, 0.753, 0.702, 0.659]]
    for percent, k_e in zip(table[0], table[1]):
        if reliability <= percent:
            print("reliability found in table:", percent)
            return k_e
    print("Reliability above 99.999%. Defaulting to k_e = 0.659.")
    return 0.659

def find_S_e(S_ut, *, units = "metric", k_i = {}, finish = None, d = None, loading = None, T = None, reliability = None, printing = True):
    k_i = dict(k_i)

    if "k_a" not in k_i and finish in ["machined", "cold-drawn", "ground", "hot-rolled", "as-forged", "polished"]:
        k_i["k_a"] = find_k_a(S_ut, units, finish)
    elif "k_a" not in k_i:
        k_i["k_a"] = 1
        if printing:
            print("Refer to figure 6-24 to specify a k_a value. S_ut = {:.2e} {}. Defaulting to k_a = 1.".format(S_ut, units))
    
    if "k_b" not in k_i and d is not None and loading is not None:
        # use d = h*b for rectangular cross sections
        k_i["k_b"] = find_k_b(d, units, loading)
    elif "k_b" not in k_i:
        if printing:
            print("Define a diameter and loading to specify a k_b value. Defaulting to k_b = 1.")
        k_i["k_b"] = 1
    
    if "k_c" not in k_i and loading is not None:
        k_i["k_c"] = find_k_c(loading)
    elif "k_c" not in k_i:
        if printing:
            print("Define a loading to specify a k_c value. Defaulting to k_c = 1.")
        k_i["k_c"] = 1
    
    if "k_d" not in k_i and T is not None:
        k_i["k_d"] = find_k_d(T, units)
    elif "k_d" not in k_i:
        if printing:
            print("Define a temperature to specify a k_d value. Defaulting to k_d = 1.")
        k_i["k_d"] = 1
    
    if "k_e" not in k_i and reliability is not None:
        k_i["k_e"] = find_k_e(reliability)
    elif "k_e" not in k_i:
        if printing:
            print("Define a reliability to specify a k_e value. Defaulting to k_e = 1.")
        k_i["k_e"] = 1

    if printing:
        for key in ["k_a", "k_b", "k_c", "k_d", "k_e"]:
            print(f"{key}: {k_i[key]}")

    # equation 6-17
    return k_i["k_a"] * k_i["k_b"] * k_i["k_c"] * k_i["k_d"] * k_i["k_e"] * find_S_e_pr(S_ut, units)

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
    elif loading in ["bending", "bending-rectangular", "bending-rotating", "axial"]:
        if units == "metric":
            S_ut /= 1e6
            sqrt_a = 1.24 - 2.25e-3*S_ut + 1.6e-6*S_ut**2 - 4.11e-10*S_ut**3
        elif units == "imperial":
            S_ut /= 1000
            sqrt_a = 0.246 - 3.08e-3*S_ut + 1.51e-5*S_ut**2 - 2.67e-8*S_ut**3
        else:
            raise ValueError("Invalid units. Use 'metric' or 'imperial'.")
    elif loading == "mixed":
        print("Son, you gotta break that up")
        raise ValueError("Mixed loading not implemented for q calculation.")
    else:
        raise ValueError("Invalid loading. Use 'torsion', 'bending', 'bending-rectangular', 'bending-rotating', 'axial', or 'mixed'.")
        
    q = 1/(1+sqrt_a/np.sqrt(r))
    print("q:", q)
    if q < 0.2:
        return 0.2
    return q

def find_K_f(K_t, r, S_ut, units = "metric", loading = None, q = None):
    # equation 6-32
    if q is None:
        q = find_q(r, S_ut, units, loading)
    return 1 + q*(K_t - 1)
    
def find_I_circle(d):
    return np.pi*d**4/64

def find_I_rectangle(w, h):
    return w*h**3/12

def find_J_circle(d):
    return np.pi*d**4/32

def find_J_rectangle(b, h):
    # b = smaller dimension
    if b > h:
        b, h = h, b

    return (1/3) * b * h**3 * (
        1 - 0.63*(b/h) + 0.052*(b/h)**5
    )

def find_I(shape, **kwargs):
    if shape == "circle":
        return find_I_circle(kwargs["d"])
    elif shape == "rectangle":
        return find_I_rectangle(kwargs["w"], kwargs["h"])
    else:
        raise ValueError("Invalid shape. Use 'circle' or 'rectangle'.")
    
def convert_to_pref_size(x, units):
    # Table A-17
    decimal = [
        0.010, 0.012, 0.016, 0.020, 0.025, 0.032, 0.040, 0.05, 0.06, 0.08,
        0.10, 0.12, 0.16, 0.20, 0.24, 0.30, 0.40, 0.50, 0.60, 0.80,
        1.00, 1.20, 1.40, 1.60, 1.80, 2.0, 2.4, 2.6, 2.8, 3.0,
        3.2, 3.4, 3.6, 3.8, 4.0, 4.2, 4.4, 4.6, 4.8, 5.0,
        5.2, 5.4, 5.6, 5.8, 6.0, 7.0, 7.5, 8.5, 9.0, 9.5,
        10.0, 10.5, 11.0, 11.5, 12.0, 12.5, 13.0, 13.5, 14.0, 14.5,
        15.0, 15.5, 16.0, 16.5, 17.0, 17.5, 18.0, 18.5, 19.0, 19.5,
        20.0,
    ]
    millimeter = [
        0.05, 0.06, 0.08, 0.10, 0.12, 0.16, 0.20, 0.25, 0.30, 0.40,
        0.50, 0.60, 0.70, 0.80, 0.90, 1.0, 1.1, 1.2, 1.4, 1.5,
        1.6, 1.8, 2.0, 2.2, 2.5, 2.8, 3.0, 3.5, 4.0, 4.5,
        5.0, 5.5, 6.0, 6.5, 7.0, 8.0, 9.0, 10, 11, 12,
        14, 16, 18, 20, 22, 25, 28, 30, 32, 35,
        40, 45, 50, 60, 80, 100, 120, 140, 160, 180,
        200, 250, 300,
    ]
    if units == "imperial":
        for i in range(len(decimal)):
            if x <= decimal[i]:
                return decimal[i]
    elif units == "metric":
        for i in range(len(millimeter)):
            if x <= millimeter[i]:
                return millimeter[i]
    else:
        raise ValueError("Invalid units. Use 'metric' or 'imperial'.")
    
def find_sig_a(sig_max, sig_min):
    # equation 6-8
    return abs(sig_max - sig_min)/2

def find_sig_m(sig_max, sig_min):
    # equation 6-9
    return (sig_max + sig_min)/2

def find_stress_ratio(sig_max, sig_min):
    # equation 6-37
    if sig_max == 0:
        return np.inf
    else:
        return sig_min/sig_max

def find_n_f(sig_a, sig_m, S_e, S_ut):
    # equations 6-41 and 6-42
    # S_e is found from find_S_e()
    if sig_m < 0:
        if sig_a == 0:
            return np.inf
        return S_e/sig_a
    if sig_a == 0 and sig_m == 0:
        return np.inf
    return 1/(sig_a/S_e + sig_m/S_ut)

def find_n_y(sig_a, sig_m, S_y):
    # equation 6-43
    # S_y is the yield strength
    return S_y/(sig_a + abs(sig_m))

def find_sig_pr(sig_bending, sig_axial, tau):
    # equation 6-66
    # don't forget to apply stress concentration factors
    return np.sqrt((sig_bending + sig_axial)**2 + 3*tau**2)

def plot_shear_and_moment(positions, forces, units, zero = False, plotting = True):
    # 1D analysis
    x = np.linspace(0, max(positions), 1000)

    V = np.zeros_like(x)
    for pos, F in zip(positions, forces):
        V += F * (x >= pos)
    if zero:
        V[0] = 0 # hack

    M = np.zeros_like(x)
    for pos, F in zip(positions, forces):
        M += F * (x - pos) * (x >= pos)
    
    if plotting:
        import matplotlib.pyplot as plt
        fig, axs = plt.subplots(2, 1, figsize=(12, 8))
        axs[0].plot(x, V)
        axs[0].set_title("Shear Force Diagram")
        if units == "imperial":
            axs[0].set_xlabel("x (in)")
            axs[0].set_ylabel("V (lbf)")
        elif units == "metric":
            axs[0].set_xlabel("x (m)")
            axs[0].set_ylabel("V (N)")
        axs[0].grid()

        axs[1].plot(x, M)
        axs[1].set_title("Bending Moment Diagram")
        if units == "imperial":
            axs[1].set_xlabel("x (in)")
            axs[1].set_ylabel("M (in-lbf)")
        elif units == "metric":
            axs[1].set_xlabel("x (m)")
            axs[1].set_ylabel("M (N-m)")
        axs[1].grid()
        plt.tight_layout()
        plt.show()

    return x, V, M

def find_sig_eff(sig, tau, K_f, K_fs):
    return np.sqrt((K_f*sig)**2 + 3*(K_fs*tau)**2)




