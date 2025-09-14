# 🌱 Farm Sustainability Optimizer

A **Streamlit web application** that helps farmers plan crop allocation sustainably by optimizing for CO₂ emissions and water usage while staying within budget and soil compatibility constraints.

---

## Features

- **Interactive Farm Setup:**  
  - Select soil type, location, and total farm size (acres).  
  - Input budget constraints.

- **Crop Allocation Visualization:**  
  - Allocate acres to crops interactively.  
  - See a **matrix-style farm layout** visualizing crop distribution.  
  - Color-coded map with legend for easy interpretation.

- **Sustainability Optimization:**  
  - Optimize crop allocation using **linear programming (PuLP)** to minimize CO₂ emissions and water usage.  
  - Ensures:
    - Total acres match farm size  
    - Budget constraints are respected  
    - Only in-season crops are considered

- **Comparative Analytics:**  
  - Compare **current allocation** vs **optimized allocation**  
  - Visualize CO₂ footprint and water usage reduction  
  - Highlight sustainability gains

---

## Installation

1. **Clone the repository:**  
   ```bash
   git clone https://github.com/your-username/farm-sustainability-optimizer.git
   cd farm-sustainability-optimizer

2. **Install dependencies:**
Make sure you have Python 3.9+ installed:
pip install -r requirements.txt

3. **Prepare crop data:**
Ensure a crops_data.csv file exists with columns:
- crop
- soil_types (list of compatible soils, e.g., ["Loamy", "Sandy"])
- cost_per_acre
- co2_per_acre
- water_per_acre
- season_start (month as integer)
- season_end (month as integer
- Additional crop details (optional)

**Usage**
Run the Streamlit app:
streamlit run sim.py

**Steps in the app:**
1. Enter farm details: soil type, location, and total acres.
2. Input your budget.
3. Allocate crops to acres manually or use the Optimize Allocation button.
4. Visualize farm layout and crop distribution.
5. View optimized allocation and sustainability metrics.
6. Compare current vs optimized CO₂ emissions and water usage.

**Tech Stack**
- Python
- Streamlit – Frontend UI
- Pandas & NumPy – Data processing
- Matplotlib – Visualization
- PuLP – Linear programming optimization

**License**
MIT License – feel free to use and modify for your own sustainable farming projects.

**Future Improvements**
- Integrate regional climate data for more accurate sustainability metrics
- Add crop rotation planning for soil health
- Support multi-farm optimization
- Interactive map layout for large farms
