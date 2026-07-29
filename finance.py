"""
Core Financial Calculations & Data Processing Module
"""

from typing import List, Dict, Any
import pandas as pd
import streamlit as st


@st.cache_data
def calculate_emi(principal: float, annual_interest_rate: float, tenure_years: int) -> Dict[str, float]:
    """Calculates monthly EMI and loan repayment metrics using the standard Reducing Balance formula."""
    if annual_interest_rate <= 0 or tenure_years <= 0 or principal <= 0:
        return {
            "monthly_emi": 0.0,
            "total_payment": 0.0,
            "total_interest": 0.0,
            "interest_pct": 0.0,
            "monthly_rate": 0.0,
            "total_emis": 0,
        }

    monthly_rate = annual_interest_rate / (12 * 100)
    total_emis = int(tenure_years * 12)

    numerator = principal * monthly_rate * ((1 + monthly_rate) ** total_emis)
    denominator = ((1 + monthly_rate) ** total_emis) - 1
    monthly_emi = numerator / denominator if denominator != 0 else 0

    total_payment = monthly_emi * total_emis
    total_interest = max(0.0, total_payment - principal)
    interest_pct = (total_interest / principal) * 100 if principal > 0 else 0.0

    return {
        "monthly_emi": round(monthly_emi, 2),
        "total_payment": round(total_payment, 2),
        "total_interest": round(total_interest, 2),
        "interest_pct": round(interest_pct, 2),
        "monthly_rate": monthly_rate,
        "total_emis": total_emis,
    }


@st.cache_data
def generate_scenarios(principal: float, rates: List[float], tenures: List[int]) -> pd.DataFrame:
    """Generates a DataFrame containing sequential combinations of Principal, Interest Rates, and Tenures."""
    data = []
    scenario_id = 1

    for rate in rates:
        for tenure in tenures:
            res = calculate_emi(principal, rate, tenure)
            data.append({
                "Scenario": f"Scen {scenario_id} ({rate}% - {tenure}Y)",
                "Principal": principal,
                "Interest Rate": float(rate),
                "Tenure": int(tenure),
                "Monthly EMI": res["monthly_emi"],
                "Total Interest": res["total_interest"],
                "Total Repayment": res["total_payment"],
                "Interest %": res["interest_pct"],
                "Total EMIs": res["total_emis"]
            })
            scenario_id += 1

    df = pd.DataFrame(data)
    if not df.empty:
        cheapest_interest = df["Total Interest"].min()
        df["Difference from Cheapest Option"] = round(df["Total Interest"] - cheapest_interest, 2)
        df["Rank"] = df["Total Interest"].rank(method="min").astype(int)

    return df


@st.cache_data
def generate_amortization(principal: float, annual_interest_rate: float, tenure_years: int) -> pd.DataFrame:
    """Generates a complete monthly amortization schedule for a given loan configuration."""
    monthly_rate = annual_interest_rate / (12 * 100)
    total_emis = int(tenure_years * 12)
    res = calculate_emi(principal, annual_interest_rate, tenure_years)
    emi = res["monthly_emi"]

    schedule = []
    opening_balance = principal

    for month in range(1, total_emis + 1):
        if opening_balance <= 0:
            break

        interest_paid = opening_balance * monthly_rate
        principal_paid = emi - interest_paid

        if month == total_emis or principal_paid > opening_balance:
            principal_paid = opening_balance
            emi = principal_paid + interest_paid
            closing_balance = 0.0
        else:
            closing_balance = opening_balance - principal_paid

        schedule.append({
            "Month": month,
            "Opening Balance": round(opening_balance, 2),
            "EMI": round(emi, 2),
            "Principal Paid": round(principal_paid, 2),
            "Interest Paid": round(interest_paid, 2),
            "Closing Balance": round(max(0.0, closing_balance), 2),
        })

        opening_balance = closing_balance

    return pd.DataFrame(schedule)