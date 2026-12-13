import math

# Water properties (roughly constant around 20 °C)
CP_W = 4180      # J/kg.K
RHO_W = 996      # kg/m3
MU_W = 0.001005  # Pa.s
K_W = 0.603      # W/m.K


def lmtd(th_in, th_out, tc_in, tc_out):
    """Log-mean temperature difference for counter-current flow (°C)."""
    dt_a = th_in - tc_out
    dt_b = th_out - tc_in
    if abs(dt_a - dt_b) < 1e-9:
        return dt_a
    return (dt_a - dt_b) / math.log(dt_a / dt_b)


def design(Q_kW, th_in, th_out, tc_in, tc_out, do, di, L, passes=1,
           h_shell=3500, F_in=0.00015, F_out=0.0001, k_wall=16.3):
    """Size a shell-and-tube exchanger (water in tubes) for one tube size.

    Iterates on the number of tubes, because tube velocity -> h -> U -> area -> tubes.
    """
    Q = Q_kW * 1000
    dT_lm = lmtd(th_in, th_out, tc_in, tc_out)
    m_water = Q / (CP_W * (tc_out - tc_in))      # kg/s
    V_water = m_water / RHO_W                    # m3/s
    Pr = CP_W * MU_W / K_W

    N = 100  # first guess
    for _ in range(100):
        flow_area = (N / passes) * math.pi * di**2 / 4   # tubes per pass
        u = V_water / flow_area
        Re = RHO_W * u * di / MU_W
        Nu = 0.023 * Re**0.8 * Pr**0.4           # Dittus-Boelter
        h_tube = Nu * K_W / di
        # Overall coefficient based on outside area
        inv_U = (1 / h_shell + F_out
                 + do * math.log(do / di) / (2 * k_wall)
                 + (do / di) * F_in
                 + (do / di) / h_tube)
        U = 1 / inv_U
        A = Q / (U * dT_lm)
        N_new = A / (math.pi * do * L)
        if abs(N_new - N) < 0.01:
            break
        N = N_new

    N_tubes = math.ceil(N)
    pitch = do + 0.006                            # square pitch, as in our report
    D_shell = 1.25 * pitch * math.sqrt(N_tubes)   # shell diameter rule from our report
    L_shell = L + 0.4
    return {
        "L_tube (m)": L, "do (m)": do, "di (m)": di, "Passes": passes,
        "velocity (m/s)": round(u, 2), "Re": round(Re), "h_tube (W/m2K)": round(h_tube),
        "U (W/m2K)": round(U), "Area (m2)": round(A, 2), "Tubes": N_tubes,
        "Shell D (m)": round(D_shell, 3), "L/D": round(L_shell / D_shell, 2),
    }


def best_passes(Q_kW, th_in, th_out, tc_in, tc_out, do, di, L, v_min=1.0, **kw):
    """Use the fewest tube passes that get the water velocity up to v_min."""
    for p in (1, 2, 4, 6, 8):
        r = design(Q_kW, th_in, th_out, tc_in, tc_out, do, di, L, passes=p, **kw)
        if r["velocity (m/s)"] >= v_min:
            return r
    return r


TUBE_SIZES = [(0.016, 0.0128), (0.020, 0.0168), (0.025, 0.0218)]
LENGTHS = [1.22, 1.83, 2.44, 3.66]

if __name__ == "__main__":
    print("LMTD:", round(lmtd(165, 45, 20, 40), 2))
    for L in LENGTHS:
        for do, di in TUBE_SIZES:
            print(best_passes(800, 165, 45, 20, 40, do, di, L))