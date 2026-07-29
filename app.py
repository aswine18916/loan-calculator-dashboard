"""
Loan EMI & Interest Comparison Dashboard
A production-quality, enterprise-grade Streamlit application.

Author: Your Name
Copyright (c) 2026 Your Name. All rights reserved.
Version: 1.0.4
"""

import io
import pandas as pd
import streamlit as st

from finance import generate_scenarios, generate_amortization
from visualizer import create_charts

# ==========================================
# PAGE CONFIGURATION & THEME STYLING
# ==========================================
st.set_page_config(
    page_title="Loan EMI Comparison Dashboard",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .main {
        background-color: #F8FAFC;
        padding: 2rem;
    }

    div.stMetric {
        background: #FFFFFF;
        padding: 16px 20px;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        border: 1px solid #E2E8F0;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    div.stMetric:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.08), 0 4px 6px -2px rgba(0, 0, 0, 0.04);
    }

    h1, h2, h3 {
        color: #0F172A;
        font-weight: 700;
    }

    .insight-card {
        background: linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%);
        border-left: 5px solid #2563EB;
        padding: 16px 20px;
        border-radius: 8px;
        margin-bottom: 12px;
        color: #1E3A8A;
        font-weight: 500;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02);
    }

    .success-card {
        background: linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%);
        border-left: 5px solid #059669;
        padding: 16px 20px;
        border-radius: 8px;
        margin-bottom: 12px;
        color: #065F46;
        font-weight: 500;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02);
    }
    </style>
""",
    unsafe_allow_html=True,
)


def main():
    st.markdown("<h1> 🏦 Loan EMI & Interest Comparison Dashboard</h1>", unsafe_allow_html=True)
    st.markdown(
        "<p style='font-size: 1.1rem; color: #64748B; margin-bottom: 2rem;'>"
        '<em>"Compare multiple loan scenarios before making your financial decision."</em>'
        "</p>",
        unsafe_allow_html=True,
    )

    # ------------------------------------------
    # SIDEBAR INPUTS
    # ------------------------------------------
    st.sidebar.header("⚙️ Loan Configuration")

    with st.sidebar.expander("💰 Loan Details", expanded=True):
        principal_input = st.text_input(
            "Principal Amount (₹)", value="", placeholder="e.g., 3000000"
        )

    with st.sidebar.expander("📈 Interest Rates (%)", expanded=True):
        rates_input = st.text_input(
            "Enter rates separated by commas", value="", placeholder="e.g., 8.5, 9, 9.5, 10",
        )

    with st.sidebar.expander("⏳ Loan Tenure (Years)", expanded=True):
        tenures_input = st.text_input(
            "Enter tenures separated by commas", value="", placeholder="e.g., 15, 20, 25, 30",
        )

    st.sidebar.button("🚀 Generate Comparison", type="primary", use_container_width=True)

    try:
        principal = float(principal_input.strip().replace(",", "")) if principal_input.strip() else 0.0
    except ValueError:
        principal = 0.0

    try:
        rates = [float(r.strip()) for r in rates_input.split(",") if r.strip()]
        rates = sorted(list(set(rates)))[:20]
    except ValueError:
        rates = []

    try:
        tenures = [int(t.strip()) for t in tenures_input.split(",") if t.strip()]
        tenures = sorted(list(set(tenures)))[:20]
    except ValueError:
        tenures = []

    if principal <= 0 or not rates or not tenures:
        st.info(
            "👈 Please enter the **Principal Amount**, **Interest Rates**, and **Loan Tenures** in the sidebar to generate comparisons.")

        # Copyright footer in sidebar
        st.sidebar.markdown("---")
        st.sidebar.markdown(
            "<div style='text-align: center; color: #64748B; font-size: 0.85rem;'>"
            "Built with ❤️ by <b>Your Name</b><br>© 2026 All Rights Reserved"
            "</div>",
            unsafe_allow_html=True
        )
        return

    df_scenarios = generate_scenarios(principal, rates, tenures)

    if df_scenarios.empty:
        st.warning("⚠️ Please provide valid numeric values for principal, interest rates, and tenures.")
        return

    # ------------------------------------------
    # KPI CARDS
    # ------------------------------------------
    st.markdown("### 📊 Executive Summary & KPIs")

    total_scenarios = len(df_scenarios)
    cheapest_row = df_scenarios.loc[df_scenarios["Total Interest"].idxmin()]
    highest_interest_row = df_scenarios.loc[df_scenarios["Total Interest"].idxmax()]
    lowest_emi_row = df_scenarios.loc[df_scenarios["Monthly EMI"].idxmin()]
    potential_savings = highest_interest_row["Total Interest"] - cheapest_row["Total Interest"]

    kpi1, kpi2, kpi3, kpi4, kpi5, kpi6 = st.columns(6)

    with kpi1:
        st.metric("Total Scenarios", f"{total_scenarios}")
    with kpi2:
        st.metric("Lowest EMI", f"₹{lowest_emi_row['Monthly EMI']:,.0f}", f"{lowest_emi_row['Scenario']}")
    with kpi3:
        st.metric("Lowest Interest", f"₹{cheapest_row['Total Interest']:,.0f}", f"{cheapest_row['Scenario']}")
    with kpi4:
        st.metric("Highest Interest", f"₹{highest_interest_row['Total Interest']:,.0f}")
    with kpi5:
        best_tenure = cheapest_row['Tenure']
        best_rate = cheapest_row['Interest Rate']
        st.metric("Best Overall", f"{best_rate}% / {best_tenure}Y")
    with kpi6:
        st.metric("Potential Savings", f"₹{potential_savings:,.0f}", "Max Difference")

    st.markdown("---")

    # ------------------------------------------
    # SCENARIO ANALYSIS PANEL
    # ------------------------------------------
    st.markdown("### 💡 Automated Scenario Analysis & Insights")

    col_insight1, col_insight2 = st.columns(2)
    with col_insight1:
        st.markdown(
            f"""
            <div class="success-card">
                <b>✅ Recommended Option (Cheapest Overall):</b><br>
                Choosing an interest rate of <b>{cheapest_row['Interest Rate']}%</b> with a tenure of <b>{cheapest_row['Tenure']} years</b> 
                results in the lowest total interest payout of <b>₹{cheapest_row['Total Interest']:,.2f}</b> 
                with a monthly EMI of <b>₹{cheapest_row['Monthly EMI']:,.2f}</b>.
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
            <div class="insight-card">
                <b>💡 Potential Savings Insight:</b><br>
                By opting for the optimal scenario over the highest cost scenario ({highest_interest_row['Interest Rate']}% for {highest_interest_row['Tenure']} years), 
                you save approximately <b>₹{potential_savings:,.2f}</b> in lifetime interest costs!
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_insight2:
        st.markdown(
            f"""
            <div class="insight-card">
                <b>📉 Lowest Monthly Outflow:</b><br>
                If monthly cash flow is your priority, the lowest EMI is <b>₹{lowest_emi_row['Monthly EMI']:,.2f}</b> 
                ({lowest_emi_row['Interest Rate']}% for {lowest_emi_row['Tenure']} years). Note that lower EMIs over extended tenures 
                significantly inflate cumulative interest payments.
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="insight-card">
                <b>📌 Golden Financial Rules:</b><br>
                • Shorter tenures drastically reduce lifetime interest burdens.<br>
                • A 1% reduction in interest rate can save several lakhs over long tenures.<br>
                • Prepayments during the initial years yield maximum interest savings.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # ------------------------------------------
    # RESULTS DATAFRAME
    # ------------------------------------------
    st.markdown("### 📋 Detailed Comparison Matrix")

    display_df = df_scenarios.copy()
    display_df["Principal"] = display_df["Principal"].apply(lambda x: f"₹{x:,.2f}")
    display_df["Monthly EMI"] = display_df["Monthly EMI"].apply(lambda x: f"₹{x:,.2f}")
    display_df["Total Interest"] = display_df["Total Interest"].apply(lambda x: f"₹{x:,.2f}")
    display_df["Total Repayment"] = display_df["Total Repayment"].apply(lambda x: f"₹{x:,.2f}")
    display_df["Interest %"] = display_df["Interest %"].apply(lambda x: f"{x:.2f}%")
    display_df["Difference from Cheapest Option"] = display_df["Difference from Cheapest Option"].apply(
        lambda x: f"₹{x:,.2f}")

    st.dataframe(display_df, use_container_width=True, height=350, hide_index=True)

    # ------------------------------------------
    # VISUALISATIONS SECTION
    # ------------------------------------------
    st.markdown("---")
    st.markdown("### 📈 Executive Visualisations & Analytics")

    scenario_names = df_scenarios["Scenario"].tolist()
    selected_scenario_name = st.selectbox("Select Scenario for Detailed Breakdown (Pie & Waterfall Charts):",
                                          scenario_names)
    selected_row_data = df_scenarios[df_scenarios["Scenario"] == selected_scenario_name].iloc[0]

    charts = create_charts(df_scenarios, selected_row_data)

    tab1, tab2, tab3, tab4 = st.tabs(
        ["📊 Bar & Grouped Charts", "🔥 Heatmap & Line", "🥧 Breakdown & Waterfall", "🫧 Bubble & Scatter"])

    with tab1:
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            st.plotly_chart(charts["bar"], use_container_width=True)
        with col_c2:
            st.plotly_chart(charts["grouped_bar"], use_container_width=True)

    with tab2:
        col_c3, col_c4 = st.columns(2)
        with col_c3:
            st.plotly_chart(charts["heatmap"], use_container_width=True)
        with col_c4:
            st.plotly_chart(charts["line"], use_container_width=True)

    with tab3:
        col_c5, col_c6 = st.columns(2)
        with col_c5:
            st.plotly_chart(charts["pie"], use_container_width=True)
        with col_c6:
            st.plotly_chart(charts["waterfall"], use_container_width=True)

    with tab4:
        col_c7, col_c8 = st.columns(2)
        with col_c7:
            st.plotly_chart(charts["bubble"], use_container_width=True)
        with col_c8:
            st.plotly_chart(charts["scatter"], use_container_width=True)

    # ------------------------------------------
    # EMI AMORTISATION SCHEDULE
    # ------------------------------------------
    st.markdown("---")
    st.markdown("### 📅 EMI Amortisation Schedule")

    st.markdown(f"View month-by-month principal and interest breakdown for **{selected_scenario_name}**.")

    amort_df = generate_amortization(
        principal=principal,
        annual_interest_rate=selected_row_data["Interest Rate"],
        tenure_years=int(selected_row_data["Tenure"])
    )

    display_amort = amort_df.copy()
    for col in ["Opening Balance", "EMI", "Principal Paid", "Interest Paid", "Closing Balance"]:
        display_amort[col] = display_amort[col].apply(lambda x: f"₹{x:,.2f}")

    st.dataframe(display_amort, use_container_width=True, height=300, hide_index=True)

    # ------------------------------------------
    # EXPORT OPTIONS
    # ------------------------------------------
    st.markdown("---")
    st.markdown("### 📥 Export Reports & Data")

    export_col1, export_col2, export_col3 = st.columns(3)

    with export_col1:
        csv_data = df_scenarios.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📄 Download Comparison CSV", data=csv_data,
            file_name="home_loan_comparison_report.csv", mime="text/csv", use_container_width=True,
        )

    with export_col2:
        excel_buffer = io.BytesIO()
        with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
            df_scenarios.to_excel(writer, sheet_name="Scenario Comparison", index=False)
            amort_df.to_excel(writer, sheet_name="Amortisation Schedule", index=False)
        excel_data = excel_buffer.getvalue()

        st.download_button(
            label="📊 Download Excel Workbook", data=excel_data,
            file_name="home_loan_comprehensive_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

    with export_col3:
        amort_csv = amort_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📑 Download Amortisation CSV", data=amort_csv,
            file_name=f"amortisation_schedule_{selected_scenario_name}.csv",
            mime="text/csv", use_container_width=True,
        )

    # Copyright footer in sidebar
    st.sidebar.markdown("---")
    st.sidebar.markdown(
        "<div style='text-align: center; color: #64748B; font-size: 0.85rem;'>"
        "Built with ❤️ by <b>Your Name</b><br>© 2026 All Rights Reserved"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()