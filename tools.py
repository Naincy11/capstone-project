import os
import pandas as pd
import matplotlib.pyplot as plt

# =========================================================
# LOAD DATASET
# =========================================================

df = pd.read_csv("sales_data.csv")

df["Date"] = pd.to_datetime(df["Date"])

df["Month"] = df["Date"].dt.to_period("M")

# =========================================================
# ADVANCED SUMMARY
# =========================================================

def generate_advanced_summary():

    total_sales = df["Sales"].sum()

    average_sales = df["Sales"].mean()

    median_sales = df["Sales"].median()

    std_sales = df["Sales"].std()

    monthly_sales = df.groupby(
        "Month",
        observed=False
    )["Sales"].sum()

    best_month = monthly_sales.idxmax()

    region_sales = df.groupby(
        "Region",
        observed=False
    )["Sales"].sum()

    best_region = region_sales.idxmax()

    product_sales = df.groupby(
        "Product",
        observed=False
    )["Sales"].sum()

    top_product = product_sales.idxmax()

    summary = f"""
Business Intelligence Summary

Total Sales:
${total_sales:,.2f}

Average Sales:
${average_sales:.2f}

Median Sales:
${median_sales:.2f}

Standard Deviation:
${std_sales:.2f}

Best Month:
{best_month}

Best Region:
{best_region}

Top Product:
{top_product}
"""

    return summary


advanced_summary = generate_advanced_summary()

# =========================================================
# DYNAMIC BUSINESS ANALYTICS TOOL
# =========================================================

def advanced_summary_tool(question):

    question_lower = question.lower()

    # -----------------------------------------------------
    # YEAR-WISE SALES
    # -----------------------------------------------------

    if "sales of" in question_lower or "sales for" in question_lower:

        import re

        years = re.findall(r'20\\d{2}', question)

        if years:

            year = int(years[0])

            yearly_data = df[df["Date"].dt.year == year]

            if yearly_data.empty:

                return f"No sales data found for {year}"

            total_sales = yearly_data["Sales"].sum()

            avg_sales = yearly_data["Sales"].mean()

            top_region = (
                yearly_data.groupby(
                    "Region",
                    observed=False
                )["Sales"]
                .sum()
                .idxmax()
            )

            top_product = (
                yearly_data.groupby(
                    "Product",
                    observed=False
                )["Sales"]
                .sum()
                .idxmax()
            )

            return f"""
Sales Analysis for {year}

Total Sales:
${total_sales:,.2f}

Average Sales:
${avg_sales:,.2f}

Top Performing Region:
{top_region}

Top Selling Product:
{top_product}
"""

    # -----------------------------------------------------
    # REGION ANALYSIS
    # -----------------------------------------------------

    if "region" in question_lower:

        region_sales = df.groupby(
            "Region",
            observed=False
        )["Sales"].sum()

        return f"""
Regional Sales Analysis

{region_sales.to_string()}
"""

    # -----------------------------------------------------
    # PRODUCT ANALYSIS
    # -----------------------------------------------------

    if "product" in question_lower:

        product_sales = df.groupby(
            "Product",
            observed=False
        )["Sales"].sum()

        return f"""
Product Sales Analysis

{product_sales.to_string()}
"""

    # -----------------------------------------------------
    # CUSTOMER SEGMENTATION
    # -----------------------------------------------------

    if "customer" in question_lower or "segment" in question_lower:

        age_bins = [0, 25, 35, 45, 55, 100]

        age_labels = [
            "18-25",
            "26-35",
            "36-45",
            "46-55",
            "55+"
        ]

        df["Age_Group"] = pd.cut(
            df["Customer_Age"],
            bins=age_bins,
            labels=age_labels,
            right=False
        )

        customer_analysis = df.groupby(
            "Age_Group",
            observed=False
        )["Sales"].mean()

        return f"""
Customer Segmentation Analysis

{customer_analysis.to_string()}
"""

    # -----------------------------------------------------
    # DEFAULT ADVANCED SUMMARY
    # -----------------------------------------------------

    return advanced_summary

# =========================================================
# VISUALIZATION FOLDER
# =========================================================

os.makedirs("visualizations", exist_ok=True)

# =========================================================
# PRODUCT CATEGORY SALES PLOT
# =========================================================

def plot_product_category_sales():

    product_sales = df.groupby(
        "Product",
        observed=False
    )["Sales"].sum()

    plt.figure(figsize=(10, 5))

    product_sales.plot(kind="bar")

    plt.title("Sales by Product Category")

    plt.xlabel("Product")

    plt.ylabel("Sales")

    plt.tight_layout()

    path = "visualizations/product_category_sales.png"

    plt.savefig(path)

    plt.close()

    return path

# =========================================================
# SALES TREND PLOT
# =========================================================

def plot_sales_trend():

    monthly_sales = df.groupby(
        "Month",
        observed=False
    )["Sales"].sum()

    plt.figure(figsize=(10, 5))

    monthly_sales.plot()

    plt.title("Sales Trend")

    plt.xlabel("Month")

    plt.ylabel("Sales")

    plt.tight_layout()

    path = "visualizations/sales_trend.png"

    plt.savefig(path)

    plt.close()

    return path

# =========================================================
# REGIONAL SALES PLOT
# =========================================================

def plot_regional_sales():

    region_sales = df.groupby(
        "Region",
        observed=False
    )["Sales"].sum()

    plt.figure(figsize=(10, 5))

    region_sales.plot(kind="bar")

    plt.title("Regional Sales")

    plt.xlabel("Region")

    plt.ylabel("Sales")

    plt.tight_layout()

    path = "visualizations/regional_sales.png"

    plt.savefig(path)

    plt.close()

    return path

# =========================================================
# CUSTOMER SEGMENTATION PLOT
# =========================================================

def plot_customer_segmentation():

    age_bins = [0, 25, 35, 45, 55, 100]

    age_labels = [
        "18-25",
        "26-35",
        "36-45",
        "46-55",
        "55+"
    ]

    df["Age_Group"] = pd.cut(
        df["Customer_Age"],
        bins=age_bins,
        labels=age_labels,
        right=False
    )

    age_group_sales = df.groupby(
        "Age_Group",
        observed=False
    )["Sales"].mean()

    plt.figure(figsize=(8, 8))

    age_group_sales.plot(
        kind="pie",
        autopct="%1.1f%%"
    )

    plt.title("Customer Segmentation")

    plt.ylabel("")

    plt.tight_layout()

    path = "visualizations/customer_segmentation.png"

    plt.savefig(path)

    plt.close()

    return path