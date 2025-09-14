import streamlit as st
import pandas as pd
import datetime
import matplotlib.pyplot as plt
import numpy as np
import math
import pulp
import ast

# Load crop sustainability data
crops_df = pd.read_csv("crops_data.csv")

st.title("🌱 Farm Sustainability Optimizer")

# Step 1: Farm details
st.subheader("Farm Details")
col1, col2, col3 = st.columns(3)
with col1:
    soil_type = st.selectbox("Soil Type", ["Loamy", "Sandy", "Clay", "Silty"])
with col2:
    location = st.text_input("Location (region/country)")
with col3:
    total_acres = st.number_input("Total farm size (acres)", min_value=1, max_value=100)

# Require all three inputs before proceeding
inputs_valid = soil_type and location.strip() and total_acres > 0
if not inputs_valid:
    st.warning("Please fill out all farm details to continue.")

if inputs_valid:
    # Create matrix visualization and crop allocation side by side
    if total_acres > 0:
        st.subheader("Farm Layout & Crop Allocation")
        
        # Calculate grid dimensions (roughly square)
        grid_size = int(math.ceil(math.sqrt(total_acres)))
        
        col_left, col_right = st.columns([2, 1])
        
        with col_right:
            st.write("**Crop Allocation**")
            
            # Add budget input above allocations
            budget = st.number_input("Budget ($)", min_value=0, value=10000)
            st.write(f"**Budget:** ${budget}")

            # Assume crops_df has a 'soil_types' column with compatible soil types as a list or comma-separated string
            # Only allow crops compatible with selected soil type and affordable within budget
            compatible_crops = []
            for crop in crops_df["crop"]:
                soil_types_str = str(crops_df[crops_df["crop"] == crop].iloc[0]["soil_types"])
                try:
                    soil_types_list = ast.literal_eval(soil_types_str)
                except Exception:
                    soil_types_list = []
                if soil_type in soil_types_list:
                    compatible_crops.append(crop)
            affordable_crops = [crop for crop in compatible_crops if crops_df[crops_df["crop"] == crop].iloc[0]["cost_per_acre"] <= budget]

            # Initialize allocations in session state if not exists
            if 'allocations' not in st.session_state:
                st.session_state.allocations = {crop: 0 for crop in crops_df["crop"]}
            
            st.markdown('<div style="max-height: 500px; overflow-y: auto; padding-right: 10px;">', unsafe_allow_html=True)
            crop_names = [crop for crop in crops_df["crop"]]
            allocations = {}
            for crop_idx, crop in enumerate(crop_names):
                crop_row = crops_df[crops_df["crop"] == crop].iloc[0]
                cost_per_acre = crop_row["cost_per_acre"]
                soil_types_str = str(crop_row["soil_types"])
                try:
                    soil_types_list = ast.literal_eval(soil_types_str)
                except Exception:
                    soil_types_list = []
                other_details = {col: crop_row[col] for col in crops_df.columns if col not in ["crop", "soil_types"]}
                unique_key = f"acres_{crop}_{crop_idx}"
                if crop in affordable_crops:
                    current_total = sum(st.session_state.allocations[c] for c in crops_df["crop"] if c != crop)
                    max_acres = min(int(total_acres) - current_total, budget // cost_per_acre)
                    with st.expander(f"{crop}", expanded=False):
                        for k, v in other_details.items():
                            st.write(f"{k}: {v}")
                        acres = st.number_input(
                            f"Acres for {crop}",
                            min_value=0,
                            max_value=max_acres,
                            step=1,
                            value=st.session_state.allocations[crop],
                            key=unique_key
                        )
                        allocations[crop] = acres
                        st.session_state.allocations[crop] = acres
                elif crop not in compatible_crops:
                    st.write(f"{crop} (Incompatible with {soil_type} soil)")
                    allocations[crop] = 0
                    st.session_state.allocations[crop] = 0
                else:
                    st.write(f"{crop} (Too expensive for budget)")
                    allocations[crop] = 0
                    st.session_state.allocations[crop] = 0
            st.markdown('</div>', unsafe_allow_html=True)

        with col_left:
            st.write("**Farm Matrix Visualization**")
            
            # Create the matrix visualization
            matrix = np.full((grid_size, grid_size), "", dtype=object)
            acre_count = 0
            
            # Fill matrix with crop allocations
            for crop, acres in allocations.items():
                for _ in range(int(acres)):
                    if acre_count < total_acres:
                        row = acre_count // grid_size
                        col = acre_count % grid_size
                        if row < grid_size and col < grid_size:
                            matrix[row, col] = crop  # Use full crop name for color mapping
                        acre_count += 1
            
            # Fill remaining with "EMPTY"
            for i in range(acre_count, int(total_acres)):
                row = i // grid_size
                col = i % grid_size
                if row < grid_size and col < grid_size:
                    matrix[row, col] = "---"
            
            # Create a color-coded visualization
            fig, ax = plt.subplots(figsize=(8, 8))
            
            # Create consistent color map for different crops
            all_crops = list(crops_df["crop"])
            fixed_palette = [
                "#FFB300", "#803E75", "#FF6800", "#A6BDD7", "#C10020", "#CEA262", "#817066",
                "#007D34", "#F6768E", "#00538A", "#FF7A5C", "#53377A", "#FF8E00", "#B32851",
                "#F4C800", "#7F180D", "#93AA00", "#593315", "#F13A13", "#232C16"
            ]
            color_map = {crop: fixed_palette[i % len(fixed_palette)] for i, crop in enumerate(all_crops)}
            color_map["---"] = "lightgray"
            color_map[""] = "white"
            
            # Plot the matrix
            for i in range(grid_size):
                for j in range(grid_size):
                    if i * grid_size + j < total_acres:
                        cell_value = matrix[i, j]
                        color = color_map.get(cell_value, "white")
                        # Draw rectangle
                        rect = plt.Rectangle((j, grid_size-1-i), 1, 1, 
                                           facecolor=color, edgecolor='black', linewidth=0.5)
                        ax.add_patch(rect)
                        # Add text
                        if cell_value and cell_value != "---":
                            ax.text(j+0.5, grid_size-1-i+0.5, cell_value[:3].upper(), 
                                   ha='center', va='center', fontsize=8, weight='bold')
                        elif cell_value == "---":
                            ax.text(j+0.5, grid_size-1-i+0.5, "EMPTY", 
                                   ha='center', va='center', fontsize=6)
            
            ax.set_xlim(0, grid_size)
            ax.set_ylim(0, grid_size)
            ax.set_aspect('equal')
            ax.set_title(f"Farm Layout ({total_acres} acres)")
            ax.set_xticks([])
            ax.set_yticks([])
            
            # Add legend for crops that are actually used
            used_crops = [crop for crop in all_crops if allocations.get(crop, 0) > 0]
            if used_crops:
                legend_elements = []
                for crop in used_crops:
                    legend_elements.append(plt.Rectangle((0,0),1,1, facecolor=color_map[crop], label=crop))
                if any(cell == "---" for row in matrix for cell in row):
                    legend_elements.append(plt.Rectangle((0,0),1,1, facecolor="lightgray", label="Empty"))
                ax.legend(handles=legend_elements, bbox_to_anchor=(1.05, 1), loc='upper left')
            
            st.pyplot(fig)
            
            remaining = total_acres - sum(allocations.values())
            st.write(f"**Remaining acres: {remaining}**")
            # Track total spent and remaining budget
            total_spent = sum(allocations[crop] * crops_df[crops_df["crop"] == crop].iloc[0]["cost_per_acre"] for crop in crops_df["crop"])
            remaining_budget = budget - total_spent
            st.write(f"**Remaining Budget:** ${remaining_budget}")

        # Prevent further crop allocation if budget is negative
        if remaining_budget < 0:
            st.error("Budget exceeded! Please reduce crop allocations.")
    else:
        allocations = {}
        remaining = 0

    # Step 2: Analyze allocation
    import pulp

    if st.button("Optimize Allocation"):
        current_month = datetime.datetime.now().month

        # -----------------------------
        # 1. Define optimization model
        # -----------------------------
        prob = pulp.LpProblem("Farm_Optimization", pulp.LpMinimize)

        # Decision variables (acres of each crop)
        crop_vars = {
            row["crop"]: pulp.LpVariable(row["crop"], lowBound=0, cat="Integer")
            for _, row in crops_df.iterrows()
        }

        # -----------------------------
        # 2. Objective: minimize CO₂ + scaled water
        # -----------------------------
        prob += pulp.lpSum([
            crop_vars[row["crop"]] * (row["co2_per_acre"] + 0.001 * row["water_per_acre"])
            for _, row in crops_df.iterrows()
        ])

        # -----------------------------
        # 3. Constraints
        # -----------------------------
        # Total acres must equal farm size
        prob += pulp.lpSum([crop_vars[c] for c in crop_vars]) == total_acres

        # Budget constraint
        prob += pulp.lpSum([
            crop_vars[row["crop"]] * row["cost_per_acre"]
            for _, row in crops_df.iterrows()
        ]) <= budget

        # Only allow in-season crops
        for _, row in crops_df.iterrows():
            in_season = (
                (row["season_start"] <= current_month <= row["season_end"])
                or (row["season_start"] > row["season_end"]
                    and (current_month >= row["season_start"] or current_month <= row["season_end"]))
            )
            if not in_season:
                prob += crop_vars[row["crop"]] == 0

        # -----------------------------
        # 4. Solve optimization
        # -----------------------------
        prob.solve(pulp.PULP_CBC_CMD(msg=0))

        # -----------------------------
        # 5. Extract results
        # -----------------------------
        optimized_allocation = {crop: v.varValue for crop, v in crop_vars.items() if v.varValue > 0}
        st.subheader("Optimized Sustainable Allocation")

        # Calculate sustainability impact
        opt_results, opt_total_co2, opt_total_water = [], 0, 0
        for crop, acres in optimized_allocation.items():
            row = crops_df[crops_df["crop"] == crop].iloc[0]
            co2 = acres * row["co2_per_acre"]
            water = acres * row["water_per_acre"]
            opt_total_co2 += co2
            opt_total_water += water
            opt_results.append({
                "Crop": crop,
                "Acres": acres,
                "CO₂ (tons)": co2,
                "Water (liters)": water
            })

        st.dataframe(pd.DataFrame(opt_results))
        st.write(f"🌍 Optimized CO₂: {opt_total_co2:.2f} tons")
        st.write(f"💧 Optimized Water: {opt_total_water:.2f} liters")

        # -----------------------------
        # 6. Comparison charts
        # -----------------------------
        # First calculate current totals from user allocation
        total_co2, total_water = 0, 0
        for crop, acres in allocations.items():
            if acres > 0:
                row = crops_df[crops_df["crop"] == crop].iloc[0]
                total_co2 += acres * row["co2_per_acre"]
                total_water += acres * row["water_per_acre"]

        st.subheader("📊 CO₂ Footprint Comparison")
        fig, ax = plt.subplots()
        ax.bar(["Current", "Optimized"], [total_co2, opt_total_co2])
        ax.set_ylabel("CO₂ (tons)")
        st.pyplot(fig)

        st.subheader("📊 Water Usage Comparison")
        fig, ax = plt.subplots()
        ax.bar(["Current", "Optimized"], [total_water, opt_total_water])
        ax.set_ylabel("Water (liters)")
        st.pyplot(fig)

        st.subheader("🔎 Sustainability Gains")
        st.write(f"🌍 CO₂ reduction: {total_co2 - opt_total_co2:.2f} tons")
        st.write(f"💧 Water savings: {total_water - opt_total_water:.2f} liters")

        # Create optimized matrix visualization
        st.subheader("🌟 Optimized Farm Layout")
        
        # Create the optimized matrix visualization
        opt_matrix = np.full((grid_size, grid_size), "", dtype=object)
        opt_acre_count = 0
        
        # Fill matrix with optimized crop allocations
        for crop, acres in optimized_allocation.items():
            for _ in range(int(acres)):
                if opt_acre_count < total_acres:
                    row = opt_acre_count // grid_size
                    col = opt_acre_count % grid_size
                    if row < grid_size and col < grid_size:
                        opt_matrix[row, col] = crop  # Use full crop name for color mapping
                    opt_acre_count += 1
        
        # Fill remaining with "EMPTY"
        for i in range(opt_acre_count, int(total_acres)):
            row = i // grid_size
            col = i % grid_size
            if row < grid_size and col < grid_size:
                opt_matrix[row, col] = "---"
        
        # Create optimized visualization
        opt_fig, opt_ax = plt.subplots(figsize=(8, 8))
        
        # Plot the optimized matrix
        for i in range(grid_size):
            for j in range(grid_size):
                if i * grid_size + j < total_acres:
                    cell_value = opt_matrix[i, j]
                    color = color_map.get(cell_value, "white")
                    # Draw rectangle
                    rect = plt.Rectangle((j, grid_size-1-i), 1, 1, 
                                       facecolor=color, edgecolor='black', linewidth=0.5)
                    opt_ax.add_patch(rect)
                    # Add text
                    if cell_value and cell_value != "---":
                        opt_ax.text(j+0.5, grid_size-1-i+0.5, cell_value[:3].upper(), 
                               ha='center', va='center', fontsize=8, weight='bold')
                    elif cell_value == "---":
                        opt_ax.text(j+0.5, grid_size-1-i+0.5, "EMPTY", 
                               ha='center', va='center', fontsize=6)
        
        opt_ax.set_xlim(0, grid_size)
        opt_ax.set_ylim(0, grid_size)
        opt_ax.set_aspect('equal')
        opt_ax.set_title(f"Optimized Farm Layout ({total_acres} acres)")
        opt_ax.set_xticks([])
        opt_ax.set_yticks([])
        
        # Add legend for optimized crops
        opt_used_crops = [crop for crop in all_crops if crop in optimized_allocation and optimized_allocation[crop] > 0]
        if opt_used_crops:
            legend_elements = []
            for crop in opt_used_crops:
                legend_elements.append(plt.Rectangle((0,0),1,1, facecolor=color_map[crop], label=crop))
            if any(cell == "---" for row in opt_matrix for cell in row):
                legend_elements.append(plt.Rectangle((0,0),1,1, facecolor="lightgray", label="Empty"))
            opt_ax.legend(handles=legend_elements, bbox_to_anchor=(1.05, 1), loc='upper left')
        
        st.pyplot(opt_fig)
else:
    allocations = {}
    remaining = 0
