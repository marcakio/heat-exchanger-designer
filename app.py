import pandas as pd
import streamlit as st

from hx import LENGTHS, TUBE_SIZES, best_passes, lmtd

st.set_page_config(page_title="Heat Exchanger Designer", layout="wide")
st.title("Shell-and-Tube Heat Exchanger Designer")
st.write("Built by Marc Akio · sizes a water-cooled shell-and-tube exchanger "
         "and compares 12 tube sizes and lengths.")

# ---- Inputs (sidebar) ----
st.sidebar.header("Process conditions")
Q = st.sidebar.number_input("Heat duty (kW)", value=800.0, min_value=1.0)
th_in = st.sidebar.number_input("Hot fluid in (°C)", value=165.0)
th_out = st.sidebar.number_input("Hot fluid out (°C)", value=45.0)
tc_in = st.sidebar.number_input("Cooling water in (°C)", value=20.0)
tc_out = st.sidebar.number_input("Cooling water out (°C)", value=40.0)

st.sidebar.header("Design assumptions")
h_shell = st.sidebar.number_input("Shell-side coefficient (W/m²K)", value=3500.0)
F_in = st.sidebar.number_input("Tube-side fouling (m²K/W)", value=0.00015, format="%.5f")
F_out = st.sidebar.number_input("Shell-side fouling (m²K/W)", value=0.0001, format="%.5f")

# ---- Check the inputs make sense ----
if tc_out <= tc_in or th_in <= th_out:
    st.error("Hot fluid must cool down and cooling water must heat up.")
    st.stop()
if th_in <= tc_out or th_out <= tc_in:
    st.error("Temperatures cross: the hot fluid must stay hotter than the water.")
    st.stop()

# ---- Run every design ----
rows = []
for L in LENGTHS:
    for do, di in TUBE_SIZES:
        rows.append(best_passes(Q, th_in, th_out, tc_in, tc_out, do, di, L,
                                h_shell=h_shell, F_in=F_in, F_out=F_out))
df = pd.DataFrame(rows)

# A design is acceptable if the water velocity and shell proportions are sensible
df["OK"] = (df["velocity (m/s)"].between(1.0, 2.5)) & (df["L/D"].between(4, 10))

col1, col2, col3 = st.columns(3)
col1.metric("LMTD", f"{lmtd(th_in, th_out, tc_in, tc_out):.1f} °C")
col2.metric("Cooling water flow", f"{Q * 1000 / (4180 * (tc_out - tc_in)):.1f} kg/s")
col3.metric("Designs that pass checks", f"{int(df['OK'].sum())} of {len(df)}")

# ---- Recommendation: smallest area among acceptable designs ----
ok = df[df["OK"]]
if ok.empty:
    st.warning("No design meets both checks (velocity 1–2.5 m/s, L/D 4–10). "
               "Try a different cooling-water outlet temperature.")
else:
    best = ok.loc[ok["Area (m2)"].idxmin()]
    st.success(
        f"Recommended: {best['Tubes']} tubes, {best['do (m)'] * 1000:.0f} mm OD × "
        f"{best['L_tube (m)']} m, {best['Passes']} passes · area {best['Area (m2)']} m² · "
        f"shell {best['Shell D (m)'] * 1000:.0f} mm · water velocity {best['velocity (m/s)']} m/s"
    )

st.subheader("All designs")
st.dataframe(df, hide_index=True)

st.subheader("Heat transfer area by design")
chart = df.copy()
chart["Design"] = (chart["do (m)"] * 1000).round().astype(int).astype(str) + " mm × " \
    + chart["L_tube (m)"].astype(str) + " m"
st.bar_chart(chart.set_index("Design")["Area (m2)"])

st.caption("Method: LMTD, Dittus–Boelter for tube-side water, overall U from film, wall and "
           "fouling resistances, iterating on tube count. Checks: water velocity 1–2.5 m/s, "
           "shell L/D 4–10.")
