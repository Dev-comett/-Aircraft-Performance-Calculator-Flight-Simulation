✈️ Aircraft Performance Calculator & Flight Simulation

A Streamlit-based Aircraft Performance Analysis Application that calculates key aircraft performance metrics, simulates flight scenarios, visualizes aerodynamic data, and generates downloadable reports in CSV and PDF formats.

The application allows users to input aircraft parameters such as fuel capacity, aerodynamics, thrust, weight, and velocity to analyze aircraft behavior and performance in different flight conditions.

🚀 Features

✈️ Aircraft Performance Calculations

🛢️ Fuel Range & Endurance Estimation

⚖️ Weight and Center of Gravity Analysis

🌬️ Aerodynamic Lift & Drag Calculation

🚀 Acceleration, Velocity & Distance Computation

📊 Performance Metrics Visualization

🛫 Flight Scenario Simulation

📉 Range vs Speed Performance Graphs

📋 Interactive Data Tables

💾 CSV Report Export

📄 Automated PDF Report Generation

🖥️ Interactive Streamlit Web Interface

🧮 Performance Metrics Calculated

The application computes the following aircraft metrics:

Range (nautical miles)

Endurance (hours)

Total Aircraft Weight

Center of Gravity Position

Lift Force

Drag Force

Aircraft Weight (Newton)

Acceleration

Velocity

Distance Traveled

📊 Visualizations

The system generates multiple performance charts:

Aircraft performance metric bar chart

Range vs Speed simulation graph

Flight scenario analysis plots

These visualizations help in understanding aircraft behavior under different operational conditions.

🛫 Flight Scenario Simulation

Users can simulate different flight conditions by adjusting:

Fuel capacity

True airspeed

The system then generates:

Simulated flight range

Endurance estimates

Velocity calculations

Comparative performance graphs

📄 Report Generation

The application supports exporting results as:

CSV Reports

Aircraft performance metrics

Flight simulation results

PDF Reports

Automatically generated PDF reports containing:

Calculated performance metrics

Visualization graphs

Performance classification indicator

🏗️ Tech Stack

Python

Streamlit

Pandas

NumPy

Matplotlib

FPDF

📂 Project Structure
aircraft-performance-calculator
│
├── aircraft_performance_app.py
├── requirements.txt
└── README.md
⚙️ Installation

Clone the repository.

git clone https://github.com/your-username/aircraft-performance-calculator.git
cd aircraft-performance-calculator

Install dependencies.

pip install -r requirements.txt
▶️ Run the Application

Start the Streamlit application.

streamlit run aircraft_performance_app.py

The application will run at:

http://localhost:8501
📌 Performance Classification

The system automatically classifies aircraft performance based on Lift-to-Drag ratio and range:

🟢 BEST Performance

🟠 AVERAGE Performance

🔴 WORST Performance

🎯 Use Cases

Aircraft performance analysis

Aerodynamics learning and experimentation

Flight simulation experiments

Aerospace engineering demonstrations

Educational aviation tools

👨‍💻 Author

Devansh Mishra

🔗 LinkedIn
https://www.linkedin.com/in/dev-ice/
