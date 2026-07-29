"""
Plotly Chart Generation Module
"""

from typing import Dict, Any
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def create_charts(df: pd.DataFrame, selected_row: Dict[str, Any]) -> Dict[str, go.Figure]:
    """Generates all executive Plotly analytical charts."""
    charts = {}

    # 1. Bar Chart
    fig_bar = px.bar(
        df, x="Scenario", y="Total Interest", color="Interest Rate",
        title="<b>Total Interest Payable by Scenario</b>",
        color_continuous_scale="Viridis", template="plotly_white"
    )
    fig_bar.update_layout(xaxis_tickangle=-45, margin=dict(t=50, b=50))
    charts["bar"] = fig_bar

    # 2. Grouped Bar Chart
    fig_grouped = px.bar(
        df, x="Interest Rate", y="Monthly EMI", color=df["Tenure"].astype(str),
        barmode="group", title="<b>Monthly EMI Comparison by Interest Rate & Tenure</b>",
        labels={"color": "Tenure (Years)"}, template="plotly_white"
    )
    charts["grouped_bar"] = fig_grouped

    # 3. Heatmap
    pivot_heat = df.pivot(index="Interest Rate", columns="Tenure", values="Total Interest")
    fig_heat = px.imshow(
        pivot_heat, labels=dict(x="Tenure (Years)", y="Interest Rate (%)", color="Total Interest (₹)"),
        x=pivot_heat.columns.astype(str), y=pivot_heat.index.astype(str),
        title="<b>Interest Heatmap (Rate vs Tenure)</b>", color_continuous_scale="RdYlGn_r",
        aspect="auto", template="plotly_white"
    )
    charts["heatmap"] = fig_heat

    # 4. Line Chart
    fig_line = px.line(
        df, x="Tenure", y="Total Interest", color=df["Interest Rate"].astype(str),
        markers=True, title="<b>Tenure vs. Total Interest across Interest Rates</b>",
        labels={"color": "Interest Rate (%)"}, template="plotly_white"
    )
    charts["line"] = fig_line

    # 5. Pie Chart
    pie_data = pd.DataFrame({
        "Category": ["Principal Amount", "Total Interest"],
        "Amount": [selected_row["Principal"], selected_row["Total Interest"]]
    })
    fig_pie = px.pie(
        pie_data, names="Category", values="Amount",
        title=f"<b>Cost Breakdown ({selected_row['Scenario']})</b>", hole=0.4,
        color_discrete_sequence=["#2563EB", "#F59E0B"], template="plotly_white"
    )
    charts["pie"] = fig_pie

    # 6. Waterfall Chart
    fig_waterfall = go.Figure(go.Waterfall(
        name="Repayment Breakdown", orientation="v",
        measure=["absolute", "relative", "total"],
        x=["Principal Amount", "Total Interest", "Total Repayment"],
        textposition="outside",
        text=[f"₹{selected_row['Principal']:,.0f}", f"₹{selected_row['Total Interest']:,.0f}",
              f"₹{selected_row['Total Repayment']:,.0f}"],
        y=[selected_row["Principal"], selected_row["Total Interest"], selected_row["Total Repayment"]],
        connector={"line": {"color": "rgb(63, 63, 63)"}},
    ))
    fig_waterfall.update_layout(title=f"<b>Loan Waterfall Structure ({selected_row['Scenario']})</b>",
                                template="plotly_white", showlegend=False)
    charts["waterfall"] = fig_waterfall

    # 7. Bubble Chart
    fig_bubble = px.scatter(
        df, x="Interest Rate", y="Monthly EMI", size="Total Interest", color="Tenure",
        hover_name="Scenario", title="<b>Interest Rate vs. Monthly EMI (Bubble Size = Total Interest)</b>",
        template="plotly_white", color_continuous_scale="Blues"
    )
    charts["bubble"] = fig_bubble

    # 8. Scatter Plot
    fig_scatter = px.scatter(
        df, x="Interest Rate", y="Total Repayment", color="Tenure",
        title="<b>Interest Rate vs. Total Repayment Scatter Plot</b>",
        template="plotly_white", color_continuous_scale="Teal"
    )
    charts["scatter"] = fig_scatter

    return charts