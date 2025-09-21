# aircraft_performance_app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from fpdf import FPDF
import numpy as np
import tempfile
import os

# ------------------------------
# Aircraft Performance Functions
# ------------------------------
def calculate_range(fuel_capacity, fuel_consumption_rate, true_air_speed):
    return (fuel_capacity / fuel_consumption_rate) * true_air_speed

def calculate_endurance(fuel_capacity, fuel_consumption_rate):
    return fuel_capacity / fuel_consumption_rate

def calculate_total_weight(payload, fuel_weight):
    return payload + fuel_weight

def calculate_cg_position(moment_list, total_weight):
    if total_weight == 0:
        return 0.0
    return sum(moment_list) / total_weight

def calculate_lift(cl, rho, v, s):
    return 0.5 * cl * rho * v**2 * s

def calculate_drag(cd, rho, v, s):
    return 0.5 * cd * rho * v**2 * s

def calculate_weight(mass, g):
    return mass * g

def calculate_acceleration(thrust, drag, weight, mass):
    return (thrust - drag - weight) / mass

def calculate_velocity(velocity, acceleration, time):
    return velocity + acceleration * time

def calculate_distance(velocity, time):
    return velocity * time

# ------------------------------
# Streamlit Config & Styling
# ------------------------------
st.set_page_config(page_title="Aircraft Performance Calculator", layout="wide")
st.markdown("""
<style>
.big-title {font-size:36px !important; font-weight:700; color:#1E90FF; text-align:center; margin-bottom:20px;}
.metric-card {background-color:#f9f9f9; padding:15px; border-radius:12px; box-shadow:2px 2px 8px rgba(0,0,0,0.1); margin:8px 0px;}
.metric-card h4 {margin:0; font-size:14px; color:#444;}
.metric-card p {margin:0; font-size:22px; font-weight:bold; color:#1E90FF;}
.stDownloadButton > button {background-color:#1E90FF; color:white; border-radius:10px; padding:8px 16px; border:none; font-weight:600;}
.stDownloadButton > button:hover {background-color:#104E8B; color:#fff;}
</style>
""", unsafe_allow_html=True)
st.markdown('<div class="big-title">✈️ Aircraft Performance Calculator & Flight Simulation</div>', unsafe_allow_html=True)
st.markdown("Compute aircraft performance metrics, simulate scenarios, and generate CSV/PDF reports.")

# ------------------------------
# Sidebar Inputs
# ------------------------------
st.sidebar.header("Aircraft Parameters")

with st.sidebar.expander("🛢️ Fuel & Speed"):
    fuel_capacity = st.number_input("Fuel Capacity (gallons)", value=1000.0, step=50.0)
    fuel_consumption_rate = st.number_input("Fuel Consumption Rate (gallons/hour)", value=50.0, step=1.0)
    true_air_speed = st.number_input("True Air Speed (knots)", value=150.0, step=1.0)

with st.sidebar.expander("⚖️ Weight & Balance"):
    payload = st.number_input("Payload (pounds)", value=5000.0, step=100.0)
    fuel_weight = st.number_input("Fuel Weight (pounds)", value=6000.0, step=100.0)
    moment1 = st.number_input("Moment 1 (pound-feet)", value=10000.0)
    moment2 = st.number_input("Moment 2 (pound-feet)", value=2500.0)

with st.sidebar.expander("🌬️ Aerodynamics"):
    cl = st.number_input("Lift Coefficient (Cl)", value=1.5, step=0.01)
    cd = st.number_input("Drag Coefficient (Cd)", value=0.02, step=0.001)
    rho = st.number_input("Air Density (kg/m³)", value=1.225, step=0.001)
    v = st.number_input("Velocity (m/s)", value=100.0, step=1.0)
    s = st.number_input("Wing Area (m²)", value=20.0, step=0.5)

with st.sidebar.expander("🚀 Performance"):
    mass = st.number_input("Mass (kg)", value=5000.0, step=10.0)
    g = st.number_input("Gravity (m/s²)", value=9.81, step=0.01)
    thrust = st.number_input("Thrust (N)", value=6000.0, step=100.0)
    drag = st.number_input("Drag (N)", value=5000.0, step=100.0)
    initial_velocity = st.number_input("Initial Velocity (m/s)", value=50.0, step=1.0)
    time = st.number_input("Time (s)", value=10.0, step=1.0)

# ------------------------------
# Calculations
# ------------------------------
total_weight = calculate_total_weight(payload, fuel_weight)
cg_position = calculate_cg_position([moment1, moment2], total_weight)
range_nm = calculate_range(fuel_capacity, fuel_consumption_rate, true_air_speed)
endurance_hours = calculate_endurance(fuel_capacity, fuel_consumption_rate)
lift = calculate_lift(cl, rho, v, s)
drag_calc = calculate_drag(cd, rho, v, s)
weight_newton = calculate_weight(mass, g)
acceleration = calculate_acceleration(thrust, drag, weight_newton, mass)
velocity_new = calculate_velocity(initial_velocity, acceleration, time)
distance = calculate_distance(velocity_new, time)

metrics_dict = {
    "Range (nmi)": (range_nm, "nmi"),
    "Endurance": (endurance_hours, "hours"),
    "Total Weight": (total_weight, "pounds"),
    "Center of Gravity": (cg_position, "feet"),
    "Lift": (lift, "N"),
    "Drag": (drag_calc, "N"),
    "Weight": (weight_newton, "N"),
    "Acceleration": (acceleration, "m/s²"),
    "Velocity": (velocity_new, "m/s"),
    "Distance": (distance, "m")
}

# ------------------------------
# Performance Classification
# ------------------------------
ld_ratio = lift / drag_calc if drag_calc != 0 else 0
if ld_ratio > 50 and range_nm > 4000:
    performance = "BEST"
    color = "green"
elif ld_ratio > 30 and range_nm > 2000:
    performance = "AVERAGE"
    color = "orange"
else:
    performance = "WORST"
    color = "red"

# ------------------------------
# Display Metrics as Cards
# ------------------------------
st.header("🛩️ Performance Calculations")
cols = st.columns(2)
for i, (k, v) in enumerate(metrics_dict.items()):
    with cols[i % 2]:
        st.markdown(f"""
        <div class="metric-card">
            <h4>{k}</h4>
            <p>{v[0]:.2f} {v[1]}</p>
        </div>
        """, unsafe_allow_html=True)

# Show one-word performance
st.markdown(f"<h2 style='color:{color}'>Performance: {performance}</h2>", unsafe_allow_html=True)

# ------------------------------
# Performance Graph
# ------------------------------
st.header("📊 Performance Graphs")
df_graph = pd.DataFrame({"Metric": list(metrics_dict.keys()), "Value": [v[0] for v in metrics_dict.values()]})

plt.style.use("seaborn-v0_8-darkgrid")
fig, ax = plt.subplots(figsize=(10,5))
ax.bar(df_graph["Metric"], df_graph["Value"], color="#1E90FF", alpha=0.85)
ax.set_ylabel("Value")
ax.set_title("Aircraft Performance Metrics", fontsize=14, fontweight="bold")
plt.xticks(rotation=45, ha="right")
st.pyplot(fig)

# ------------------------------
# Flight Simulation
# ------------------------------
st.header("🛫 Flight Scenario Simulation")
fuel_range = st.slider("Simulate Fuel Capacity (gallons)", 500, 2000, (500, 1500), 50)
speed_range = st.slider("Simulate True Air Speed (knots)", 100, 300, (100, 200), 10)
fuel_values = np.arange(fuel_range[0], fuel_range[1]+1, 50)
speed_values = np.arange(speed_range[0], speed_range[1]+1, 10)

simulation_data = []
sim_velocity_const = calculate_velocity(initial_velocity, acceleration, time)
for fuel in fuel_values:
    for speed in speed_values:
        sim_range = calculate_range(fuel, fuel_consumption_rate, speed)
        sim_endurance = calculate_endurance(fuel, fuel_consumption_rate)
        simulation_data.append([fuel, speed, sim_range, sim_endurance, sim_velocity_const])

df_sim = pd.DataFrame(simulation_data, columns=["Fuel (gal)", "Speed (knots)", "Range (nmi)", "Endurance (hours)", "Velocity (m/s)"])
st.dataframe(df_sim)

# Simulation Graph
fig_sim, ax_sim = plt.subplots(figsize=(10,5))
sample_fuels = fuel_values[::max(1, int(len(fuel_values)/6))]
for fuel in sample_fuels:
    subset = df_sim[df_sim["Fuel (gal)"] == fuel]
    ax_sim.plot(subset["Speed (knots)"], subset["Range (nmi)"], label=f"Fuel {fuel} gal")
ax_sim.set_xlabel("True Air Speed (knots)")
ax_sim.set_ylabel("Range (nmi)")
ax_sim.set_title("Flight Scenario: Range vs Speed", fontsize=13, fontweight="bold")
ax_sim.legend()
st.pyplot(fig_sim)

# ------------------------------
# CSV Downloads
# ------------------------------
st.header("💾 Download CSV Report")
csv_main = pd.DataFrame({
    "Metric": list(metrics_dict.keys()),
    "Value": [v[0] for v in metrics_dict.values()],
    "Unit": [v[1] for v in metrics_dict.values()]
})
st.download_button("Download Metrics CSV", csv_main.to_csv(index=False).encode('utf-8'),
                   file_name='aircraft_performance.csv', mime='text/csv')
st.download_button("Download Simulation CSV", df_sim.to_csv(index=False).encode('utf-8'),
                   file_name='simulation_results.csv', mime='text/csv')

# ------------------------------
# PDF Generation
# ------------------------------
st.header("📄 Download PDF Report")
def generate_pdf(df_main, df_sim, fig_main, fig_sim, performance_word):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Aircraft Performance Report", ln=True, align="C")
    pdf.ln(8)
    
    # Metrics Table
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 10, "Calculated Metrics:", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.ln(2)
    col_width = 90
    row_height = 8
    for i in range(len(df_main)):
        metric = str(df_main.loc[i,"Metric"])
        value_unit = f"{df_main.loc[i,'Value']:.2f} {df_main.loc[i,'Unit']}"
        pdf.cell(col_width, row_height, metric, border=1)
        pdf.cell(col_width, row_height, value_unit, border=1, ln=True)
    pdf.ln(6)
    
    # Save figures temporarily
    tmp_files = []
    try:
        tmp_main = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
        fig_main.savefig(tmp_main.name, format="png", bbox_inches="tight")
        tmp_files.append(tmp_main.name)
        tmp_main.close()
        pdf.image(tmp_files[-1], x=15, w=180)
        pdf.add_page()
        
        tmp_sim = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
        fig_sim.savefig(tmp_sim.name, format="png", bbox_inches="tight")
        tmp_files.append(tmp_sim.name)
        tmp_sim.close()
        pdf.image(tmp_files[-1], x=15, w=180)
        
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, f"Performance Indicator: {performance_word}", ln=True, align="C")
        
        return pdf.output(dest='S').encode('latin-1')
    finally:
        for f in tmp_files:
            try: os.remove(f)
            except: pass

pdf_bytes = generate_pdf(csv_main, df_sim, fig, fig_sim, performance)
st.download_button("Download PDF Report", data=pdf_bytes, file_name="aircraft_performance_report.pdf",
                   mime="application/pdf")


# ------------------------------
# Footer
# ------------------------------
st.markdown("""
<hr style="height:2px;border:none;color:#1E90FF;background-color:#1E90FF;" />
<div style='text-align: center; font-size:14px; color:#555; margin-top:10px;'>
    🛠️Developed by <strong>Devansh Mishra</strong> | 
    <a href='https://www.linkedin.com/in/dev-ice/' target='_blank'>LinkedIn</a>
</div>
""", unsafe_allow_html=True)
