# aircraft_performance_app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from fpdf import FPDF
import io
import numpy as np
import tempfile
import os

# ------------------------------
# Aircraft Performance Functions
# ------------------------------
def calculate_range(fuel_capacity, fuel_consumption_rate, true_air_speed):
    # Returns range in nautical miles (knots * hours)
    return (fuel_capacity / fuel_consumption_rate) * true_air_speed

def calculate_endurance(fuel_capacity, fuel_consumption_rate):
    return fuel_capacity / fuel_consumption_rate

def calculate_total_weight(payload, fuel_weight):
    return payload + fuel_weight

def calculate_cg_position(moment_list, total_weight):
    # moment_list should contain moments (pound-feet)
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
    # net force / mass
    return (thrust - drag - weight) / mass

def calculate_velocity(velocity, acceleration, time):
    return velocity + acceleration * time

def calculate_distance(velocity, time):
    return velocity * time

# ------------------------------
# Streamlit App
# ------------------------------
st.set_page_config(page_title="Aircraft Performance Calculator", layout="wide")
st.title("✈️ Aircraft Performance Calculator & Flight Simulation")
st.markdown("Compute aircraft performance metrics, simulate scenarios, and generate CSV/PDF reports.")

# ------------------------------
# Sidebar Inputs
# ------------------------------
st.sidebar.header("Aircraft Parameters (Defaults included)")

fuel_capacity = st.sidebar.number_input("Fuel Capacity (gallons)", value=1000.0, min_value=0.0, step=50.0)
fuel_consumption_rate = st.sidebar.number_input("Fuel Consumption Rate (gallons/hour)", value=50.0, min_value=0.0001, step=1.0)
true_air_speed = st.sidebar.number_input("True Air Speed (knots)", value=150.0, min_value=0.0, step=1.0)

payload = st.sidebar.number_input("Payload (pounds)", value=5000.0, min_value=0.0, step=100.0)
fuel_weight = st.sidebar.number_input("Fuel Weight (pounds)", value=6000.0, min_value=0.0, step=100.0)
moment1 = st.sidebar.number_input("Moment 1 (pound-feet)", value=10000.0)
moment2 = st.sidebar.number_input("Moment 2 (pound-feet)", value=2500.0)

cl = st.sidebar.number_input("Lift Coefficient (Cl)", value=1.5, step=0.01)
cd = st.sidebar.number_input("Drag Coefficient (Cd)", value=0.02, step=0.001)
rho = st.sidebar.number_input("Air Density (kg/m³)", value=1.225, step=0.001)
v = st.sidebar.number_input("Velocity (m/s)", value=100.0, min_value=0.0, step=1.0)
s = st.sidebar.number_input("Wing Area (m²)", value=20.0, min_value=0.01, step=0.5)

mass = st.sidebar.number_input("Mass (kg)", value=5000.0, min_value=0.1, step=10.0)
g = st.sidebar.number_input("Gravity (m/s²)", value=9.81, step=0.01)
thrust = st.sidebar.number_input("Thrust (N)", value=6000.0, step=100.0)
drag = st.sidebar.number_input("Drag (N)", value=5000.0, step=100.0)
initial_velocity = st.sidebar.number_input("Initial Velocity (m/s)", value=50.0, step=1.0)
time = st.sidebar.number_input("Time (s)", value=10.0, min_value=0.0, step=1.0)

# ------------------------------
# Basic Calculations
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
    "Range (nautical miles)": (range_nm, "nmi"),
    "Endurance": (endurance_hours, "hours"),
    "Total Weight": (total_weight, "pounds"),
    "Center of Gravity": (cg_position, "feet"),
    "Lift": (lift, "N"),
    "Drag (calc)": (drag_calc, "N"),
    "Weight (N)": (weight_newton, "N"),
    "Acceleration": (acceleration, "m/s²"),
    "Velocity": (velocity_new, "m/s"),
    "Distance": (distance, "m")
}

# ------------------------------
# Display Results
# ------------------------------
st.header("🛩️ Performance Calculations")
cols = st.columns(2)
left_col = cols[0]
right_col = cols[1]

with left_col:
    for i, (k, v) in enumerate(metrics_dict.items()):
        if i % 2 == 0:
            st.metric(label=k, value=f"{v[0]:.2f} {v[1]}")
with right_col:
    for i, (k, v) in enumerate(metrics_dict.items()):
        if i % 2 == 1:
            st.metric(label=k, value=f"{v[0]:.2f} {v[1]}")

# ------------------------------
# Performance Graph
# ------------------------------
st.header("📊 Performance Graphs")
df_graph = pd.DataFrame({"Metric": list(metrics_dict.keys()), "Value": [v[0] for v in metrics_dict.values()]})

fig, ax = plt.subplots(figsize=(10, 5))
ax.bar(df_graph["Metric"], df_graph["Value"])
ax.set_ylabel("Value")
ax.set_title("Aircraft Performance Metrics")
plt.xticks(rotation=45, ha="right")
st.pyplot(fig)

# ------------------------------
# Flight Scenario Simulation
# ------------------------------
st.header("🛫 Flight Scenario Simulation")
st.markdown("Vary fuel capacity and airspeed to see effects on Range, Endurance, and Velocity.")

fuel_range = st.slider("Simulate Fuel Capacity (gallons)", min_value=500, max_value=2000, value=(500, 1500), step=50)
speed_range = st.slider("Simulate True Air Speed (knots)", min_value=100, max_value=300, value=(100, 200), step=10)

fuel_values = np.arange(fuel_range[0], fuel_range[1] + 1, 50)
speed_values = np.arange(speed_range[0], speed_range[1] + 1, 10)

simulation_data = []
# Precompute velocity using current acceleration/time (kept constant per original logic)
sim_velocity_const = calculate_velocity(initial_velocity, acceleration, time)

for fuel in fuel_values:
    for speed in speed_values:
        sim_range = calculate_range(fuel, fuel_consumption_rate, speed)
        sim_endurance = calculate_endurance(fuel, fuel_consumption_rate)
        simulation_data.append([fuel, speed, sim_range, sim_endurance, sim_velocity_const])

df_sim = pd.DataFrame(simulation_data, columns=["Fuel (gal)", "Speed (knots)", "Range (nmi)", "Endurance (hours)", "Velocity (m/s)"])
st.dataframe(df_sim)

# ------------------------------
# Simulation Graphs
# ------------------------------
fig_sim, ax_sim = plt.subplots(figsize=(10, 5))
# Plot a few representative fuel curves to avoid overplotting
sample_fuels = fuel_values[::max(1, int(len(fuel_values) / 6))]  # up to 6 lines
for fuel in sample_fuels:
    subset = df_sim[df_sim["Fuel (gal)"] == fuel]
    ax_sim.plot(subset["Speed (knots)"], subset["Range (nmi)"], label=f"Fuel {fuel} gal")
ax_sim.set_xlabel("True Air Speed (knots)")
ax_sim.set_ylabel("Range (nmi)")
ax_sim.set_title("Flight Scenario: Range vs Speed for Different Fuel Capacities")
ax_sim.legend()
st.pyplot(fig_sim)

# ------------------------------
# CSV Download
# ------------------------------
st.header("💾 Download CSV Report")
csv_main = pd.DataFrame({
    "Metric": list(metrics_dict.keys()),
    "Value": [v[0] for v in metrics_dict.values()],
    "Unit": [v[1] for v in metrics_dict.values()]
})
csv = csv_main.to_csv(index=False).encode('utf-8')
st.download_button("Download CSV", data=csv, file_name='aircraft_performance.csv', mime='text/csv')

csv_sim = df_sim.to_csv(index=False).encode('utf-8')
st.download_button("Download Simulation CSV", data=csv_sim, file_name='simulation_results.csv', mime='text/csv')

# ------------------------------
# PDF Download
# ------------------------------
st.header("📄 Download PDF Report")

def generate_pdf(df_main: pd.DataFrame, df_sim: pd.DataFrame, fig_main, fig_sim) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Aircraft Performance Report", ln=True, align="C")
    pdf.ln(8)

    # Main Metrics Table
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 10, "Calculated Metrics:", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.ln(2)

    col_width = 90
    row_height = 8
    for i in range(len(df_main)):
        metric = str(df_main.loc[i, "Metric"])
        value_unit = f"{df_main.loc[i, 'Value']:.2f} {df_main.loc[i, 'Unit']}"
        pdf.cell(col_width, row_height, metric, border=1)
        pdf.cell(col_width, row_height, value_unit, border=1, ln=True)
    pdf.ln(6)

    # Save figures to temporary files because FPDF.image expects a filename
    tmp_files = []
    try:
        tmp_main = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
        fig_main.savefig(tmp_main.name, format="png", bbox_inches="tight")
        tmp_files.append(tmp_main.name)
        tmp_main.close()

        pdf.image(tmp_files[-1], x=15, w=180)
        pdf.add_page()

        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 10, "Flight Scenario Simulation:", ln=True)
        pdf.ln(4)

        tmp_sim = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
        fig_sim.savefig(tmp_sim.name, format="png", bbox_inches="tight")
        tmp_files.append(tmp_sim.name)
        tmp_sim.close()

        pdf.image(tmp_files[-1], x=15, w=180)

        # Return PDF bytes
        pdf_bytes = pdf.output(dest='S').encode('latin-1')
        return pdf_bytes
    finally:
        # cleanup temp files
        for f in tmp_files:
            try:
                os.remove(f)
            except Exception:
                pass

# create PDF bytes and provide download
pdf_bytes = generate_pdf(csv_main, df_sim, fig, fig_sim)
st.download_button("Download PDF Report", data=pdf_bytes, file_name="aircraft_performance_full_report.pdf", mime="application/pdf")
