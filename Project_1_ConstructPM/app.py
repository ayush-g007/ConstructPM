import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# -----------------------------------------------------------------------------
# PAGE CONFIGURATION & CUSTOM CSS
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="ConstructPM - Construction Operations & Material Analytics",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling for Metric Cards & Clean UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        color: #1E293B;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1rem;
        color: #64748B;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02);
    }
    .metric-val {
        font-size: 1.6rem;
        font-weight: 700;
        color: #0F172A;
    }
    .metric-lbl {
        font-size: 0.85rem;
        color: #64748B;
        font-weight: 600;
    }
    .stApp {
        background-color: #FFFFFF;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# SAMPLE DATASET INITIALIZATION
# -----------------------------------------------------------------------------
@st.cache_data
def load_initial_data():
    data = [
        {"Material": "Fe550 TMT Rebar (12mm)", "Category": "Steel", "Est_Qty": 45.0, "Act_Qty": 48.0, "Est_Unit_Price": 58000, "Act_Unit_Price": 59200, "Deliv_Status": "Delayed (SLA Breach)", "Wastage_Pct": 3.2},
        {"Material": "M30 Ready-Mix Concrete", "Category": "Concrete", "Est_Qty": 180.0, "Act_Qty": 175.0, "Est_Unit_Price": 4200, "Act_Unit_Price": 4150, "Deliv_Status": "On Time", "Wastage_Pct": 1.8},
        {"Material": "AAC Light Bricks", "Category": "Masonry", "Est_Qty": 12000.0, "Act_Qty": 12500.0, "Est_Unit_Price": 62, "Act_Unit_Price": 65, "Deliv_Status": "On Time", "Wastage_Pct": 4.5},
        {"Material": "OPC 53 Grade Cement", "Category": "Cement", "Est_Qty": 850.0, "Act_Qty": 900.0, "Est_Unit_Price": 380, "Act_Unit_Price": 395, "Deliv_Status": "Delayed", "Wastage_Pct": 2.1},
        {"Material": "Structural Steel Sections", "Category": "Steel", "Est_Qty": 25.0, "Act_Qty": 24.0, "Est_Unit_Price": 64000, "Act_Unit_Price": 64000, "Deliv_Status": "On Time", "Wastage_Pct": 1.1},
        {"Material": "Coarse Sand (M-Sand)", "Category": "Aggregates", "Est_Qty": 4500.0, "Act_Qty": 4800.0, "Est_Unit_Price": 48, "Act_Unit_Price": 52, "Deliv_Status": "Delayed (SLA Breach)", "Wastage_Pct": 5.0}
    ]
    return pd.DataFrame(data)

if 'df_materials' not in st.session_state:
    st.session_state.df_materials = load_initial_data()

# -----------------------------------------------------------------------------
# SIDEBAR CONTROLS
# -----------------------------------------------------------------------------
st.sidebar.image("https://img.icons8.com/isometric-line/100/000000/construction.png", width=70)
st.sidebar.title("ConstructPM Navigation")
page = st.sidebar.radio("Go to Section", [
    "📊 Overview & KPI Metrics",
    "📝 DPR & Material Variance Tracker",
    "📈 Wastage & Cost Analytics",
    "⚖️ Contractor SLA & Escalation Engine",
    "📄 Executive Report Generator"
])

st.sidebar.markdown("---")
st.sidebar.info("""
**Candidate Profile**: Ayush Gangwar  
**Target Profile**: PM Apprenticeship  
**Stack**: Python | Streamlit | Plotly | Pandas
""")

# Calculate Metrics
df = st.session_state.df_materials.copy()
df['Est_Total_Cost'] = df['Est_Qty'] * df['Est_Unit_Price']
df['Act_Total_Cost'] = df['Act_Qty'] * df['Act_Unit_Price']
df['Cost_Variance'] = df['Act_Total_Cost'] - df['Est_Total_Cost']
df['Qty_Variance'] = df['Act_Qty'] - df['Est_Qty']

total_est_cost = df['Est_Total_Cost'].sum()
total_act_cost = df['Act_Total_Cost'].sum()
total_cost_var = total_act_cost - total_est_cost
avg_wastage = df['Wastage_Pct'].mean()
sla_breaches = len(df[df['Deliv_Status'].str.contains('SLA Breach')])

# -----------------------------------------------------------------------------
# PAGE 1: OVERVIEW & KPI METRICS
# -----------------------------------------------------------------------------
if page == "📊 Overview & KPI Metrics":
    st.markdown('<div class="main-header">🏗️ ConstructPM: Real Estate & Construction Operations Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Data-driven Daily Progress Reporting (DPR), BOQ Cost Variance Control & Vendor SLA Management</div>', unsafe_allow_html=True)

    # Metric Cards
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="metric-card"><div class="metric-lbl">Total Estimated Cost</div><div class="metric-val">₹{total_est_cost/100000:.2f} L</div></div>', unsafe_allow_html=True)
    with c2:
        var_color = "red" if total_cost_var > 0 else "green"
        st.markdown(f'<div class="metric-card"><div class="metric-lbl">Actual Spend & Variance</div><div class="metric-val" style="color:{var_color}">₹{total_act_cost/100000:.2f} L ({total_cost_var/total_est_cost*100:+.1f}%)</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card"><div class="metric-lbl">Average Handling Wastage</div><div class="metric-val">{avg_wastage:.1f}%</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="metric-card"><div class="metric-lbl">Vendor SLA Breaches</div><div class="metric-val" style="color:#DC2626">{sla_breaches} Incidents</div></div>', unsafe_allow_html=True)

    st.markdown("---")

    col_left, col_right = st.columns([6, 4])
    with col_left:
        st.subheader("Cost Variance by Material Category")
        fig_bar = px.bar(
            df,
            x="Material",
            y="Cost_Variance",
            color="Category",
            text_auto='.2s',
            title="Material Cost Overrun (+) / Savings (-) in INR",
            color_discrete_sequence=px.colors.qualitative.Bold
        )
        fig_bar.update_layout(xaxis_tickangle=-30)
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_right:
        st.subheader("Delivery SLA Compliance Share")
        fig_pie = px.pie(
            df,
            names="Deliv_Status",
            title="Consignment Delivery Status",
            color_discrete_map={"On Time": "#10B981", "Delayed": "#F59E0B", "Delayed (SLA Breach)": "#EF4444"}
        )
        st.plotly_chart(fig_pie, use_container_width=True)

# -----------------------------------------------------------------------------
# PAGE 2: DPR & MATERIAL VARIANCE TRACKER
# -----------------------------------------------------------------------------
elif page == "📝 DPR & Material Variance Tracker":
    st.title("📝 Daily Progress Report (DPR) & BOQ Material Tracker")
    st.write("Interactively log raw material consignments and calculate variance against BOQ estimations.")

    st.subheader("Current Material Consumption Register")
    edited_df = st.data_editor(
        df[["Material", "Category", "Est_Qty", "Act_Qty", "Est_Unit_Price", "Act_Unit_Price", "Deliv_Status", "Wastage_Pct"]],
        num_rows="dynamic",
        use_container_width=True
    )

    st.markdown("---")
    st.subheader("➕ Add New Consignment Entry")
    with st.form("add_material_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            new_mat = st.text_input("Material Name", placeholder="e.g. Ready-Mix Concrete M25")
            new_cat = st.selectbox("Category", ["Steel", "Concrete", "Masonry", "Cement", "Aggregates", "Finishes"])
        with col2:
            new_est_q = st.number_input("Estimated BOQ Qty", min_value=1.0, value=100.0)
            new_act_q = st.number_input("Actual Received Qty", min_value=1.0, value=105.0)
        with col3:
            new_est_p = st.number_input("Estimated Price (₹)", min_value=1.0, value=500.0)
            new_act_p = st.number_input("Actual Price (₹)", min_value=1.0, value=520.0)

        col4, col5 = st.columns(2)
        with col4:
            new_status = st.selectbox("Delivery Status", ["On Time", "Delayed", "Delayed (SLA Breach)"])
        with col5:
            new_wastage = st.slider("Handling Wastage %", 0.0, 10.0, 2.5)

        submit_btn = st.form_submit_button("Log Consignment Entry")
        if submit_btn and new_mat:
            new_row = pd.DataFrame([{
                "Material": new_mat, "Category": new_cat, "Est_Qty": new_est_q,
                "Act_Qty": new_act_q, "Est_Unit_Price": new_est_p, "Act_Unit_Price": new_act_p,
                "Deliv_Status": new_status, "Wastage_Pct": new_wastage
            }])
            st.session_state.df_materials = pd.concat([st.session_state.df_materials, new_row], ignore_index=True)
            st.success(f"Added {new_mat} successfully!")
            st.rerun()

# -----------------------------------------------------------------------------
# PAGE 3: WASTAGE & COST ANALYTICS
# -----------------------------------------------------------------------------
elif page == "📈 Wastage & Cost Analytics":
    st.title("📈 Material Wastage & Cost Analytics")
    st.write("Deep-dive into site handling wastage rates against acceptable civil threshold targets (<2.5%).")

    fig_wastage = px.scatter(
        df,
        x="Act_Qty",
        y="Wastage_Pct",
        size="Act_Total_Cost",
        color="Material",
        text="Material",
        title="Material Wastage Rate vs Actual Quantity Consumed (Bubble Size = Total Spend)",
        labels={"Act_Qty": "Actual Quantity Consumed", "Wastage_Pct": "Wastage Rate (%)"}
    )
    fig_wastage.add_hline(y=2.5, line_dash="dash", line_color="red", annotation_text="Max Acceptable Wastage (2.5%)")
    st.plotly_chart(fig_wastage, use_container_width=True)

    st.subheader("Wastage Reduction Recommendations")
    high_wastage = df[df['Wastage_Pct'] > 2.5]
    if not high_wastage.empty:
        for idx, row in high_wastage.iterrows():
            st.warning(f"⚠️ **{row['Material']}**: Wastage rate is **{row['Wastage_Pct']}%** (Target < 2.5%). Recommend implementing covered tarpaulin storage and strict site issue logging.")

# -----------------------------------------------------------------------------
# PAGE 4: CONTRACTOR SLA & ESCALATION ENGINE
# -----------------------------------------------------------------------------
elif page == "⚖️ Contractor SLA & Escalation Engine":
    st.title("⚖️ Contractor SLA Compliance & Escalation Engine")
    st.write("Automated rule engine to evaluate contractor delays and generate contract penalty notifications.")

    c1, c2 = st.columns(2)
    with c1:
        vendor_name = st.selectbox("Select Vendor / Contractor", ["BuildCorp Logistics", "Apex Steel Traders", "Mahavir Cement Ltd", "City Readymix Concrete"])
        delay_days = st.slider("Delivery Delay (Days)", 0, 10, 3)
    with c2:
        defect_type = st.selectbox("Quality Defect Type", ["None (Passed QC)", "Dimensional Non-conformance", "Strength Test Failure", "High Moisture / Damage"])
        contract_val = st.number_input("Contract Purchase Order Value (₹)", value=500000)

    # Rule Engine Logic
    escalation_level = "Level 0 (Normal)"
    penalty_pct = 0.0
    action_text = "No penalty applicable. Proceed with standard payment."

    if delay_days >= 5 or defect_type == "Strength Test Failure":
        escalation_level = "🔴 Level 3 (Critical Escalation)"
        penalty_pct = 5.0
        action_text = "Issue formal Breach Notice, withhold payment, and initiate contractor substitution."
    elif delay_days >= 3 or defect_type != "None (Passed QC)":
        escalation_level = "🟡 Level 2 (Moderate Escalation)"
        penalty_pct = 2.0
        action_text = "Enforce 2% penalty deduction on PO invoice and require corrective action plan within 48 hrs."
    elif delay_days >= 1:
        escalation_level = "🟢 Level 1 (Minor Escalation)"
        penalty_pct = 0.0
        action_text = "Issue written SLA delay warning to vendor account manager."

    penalty_amount = contract_val * (penalty_pct / 100)

    st.markdown("---")
    st.subheader("Generated SLA Assessment")
    res1, res2, res3 = st.columns(3)
    res1.metric("Escalation Status", escalation_level)
    res2.metric("Contract Penalty Fee", f"₹{penalty_amount:,.2f} ({penalty_pct}%)")
    res3.metric("Vendor Name", vendor_name)

    st.info(f"**Recommended Action**: {action_text}")

# -----------------------------------------------------------------------------
# PAGE 5: EXECUTIVE REPORT GENERATOR
# -----------------------------------------------------------------------------
elif page == "📄 Executive Report Generator":
    st.title("📄 Executive Summary & Report Export")
    st.write("Generate executive status reports for project sponsors and export cost datasets.")

    st.markdown("### Executive Project Summary")
    st.markdown(f"""
    **Project Title**: Residential Tower Construction Material Control  
    **Project Lead**: Ayush Gangwar (Operations PM Candidate)  
    
    * **Cost Status**: Cumulative cost variance recorded at **₹{total_cost_var:,.2f}** ({total_cost_var/total_est_cost*100:+.1f}%).
    * **Wastage Audit**: Average material wastage rate is **{avg_wastage:.1f}%**.
    * **Vendor Performance**: Identified **{sla_breaches} SLA breach incidents** requiring contractor penalty enforcement.
    """)

    st.subheader("📥 Export Material Cost Dataset")
    csv_data = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download Full Material Analytics CSV",
        data=csv_data,
        file_name="constructpm_material_analytics.csv",
        mime="text/csv"
    )
