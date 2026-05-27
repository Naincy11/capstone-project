"""
Advanced Sales Data Summary & Analytics Report
----------------------------------------------

Features:
✓ Data cleaning
✓ Time-based sales analysis
✓ Product analysis
✓ Regional analysis
✓ Customer segmentation
✓ Statistical analysis
✓ Correlation analysis
✓ Automated insights generation
✓ Charts generation
✓ Excel report export

Required Libraries:
pip install pandas numpy matplotlib openpyxl xlsxwriter

Input:
- sales_data.csv

Output:
- advanced_sales_report.xlsx
- charts/*.png
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# =========================================================
# CONFIGURATION
# =========================================================

INPUT_FILE = "sales_data.csv"
OUTPUT_EXCEL = "advanced_sales_report.xlsx"
CHART_DIR = "charts"

os.makedirs(CHART_DIR, exist_ok=True)

# =========================================================
# LOAD DATA
# =========================================================

print("Loading data...")

df = pd.read_csv(INPUT_FILE)

# =========================================================
# DATA PREPARATION
# =========================================================

print("Preparing data...")

# Convert date column
df['Date'] = pd.to_datetime(df['Date'])
# Time columns
df['Year'] = df['Date'].dt.year
df['Month'] = df['Date'].dt.month_name()
df['Month_Num'] = df['Date'].dt.month
df['Quarter'] = df['Date'].dt.quarter
df['Week'] = df['Date'].dt.isocalendar().week

# Age segmentation
bins = [18, 25, 35, 45, 60, 100]
labels = ['18-25', '26-35', '36-45', '46-60', '60+']

df['Age_Group'] = pd.cut(
    df['Customer_Age'],
    bins=bins,
    labels=labels
)

# =========================================================
# OVERALL SUMMARY
# =========================================================

print("Generating overall summary...")

overall_summary = pd.DataFrame({
    'Metric': [
        'Total Records',
        'Total Sales',
        'Average Sales',
        'Median Sales',
        'Maximum Sale',
        'Minimum Sale',
        'Sales Std Deviation',
        'Average Customer Age',
        'Average Satisfaction'
    ],
    'Value': [
        len(df),
        df['Sales'].sum(),
        df['Sales'].mean(),
        df['Sales'].median(),
        df['Sales'].max(),
        df['Sales'].min(),
        df['Sales'].std(),
        df['Customer_Age'].mean(),
        df['Customer_Satisfaction'].mean()
    ]
})

# =========================================================
# SALES PERFORMANCE BY TIME
# =========================================================

print("Generating time analysis...")

monthly_sales = df.groupby(
    ['Year', 'Month_Num', 'Month']
)['Sales'].agg(
    Total_Sales='sum',
    Average_Sales='mean',
    Median_Sales='median',
    Transactions='count'
).reset_index().sort_values(
    ['Year', 'Month_Num']
)

quarterly_sales = df.groupby(
    ['Year', 'Quarter']
)['Sales'].agg(
    Total_Sales='sum',
    Average_Sales='mean',
    Median_Sales='median',
    Transactions='count'
).reset_index()

daily_sales = df.groupby('Date')['Sales'].sum().reset_index()

# =========================================================
# PRODUCT ANALYSIS
# =========================================================

print("Generating product analysis...")

product_analysis = df.groupby('Product').agg(
    Total_Sales=('Sales', 'sum'),
    Average_Sales=('Sales', 'mean'),
    Median_Sales=('Sales', 'median'),
    Std_Deviation=('Sales', 'std'),
    Transactions=('Sales', 'count'),
    Avg_Satisfaction=('Customer_Satisfaction', 'mean')
).sort_values(by='Total_Sales', ascending=False)

# =========================================================
# REGIONAL ANALYSIS
# =========================================================

print("Generating regional analysis...")

regional_analysis = df.groupby('Region').agg(
    Total_Sales=('Sales', 'sum'),
    Average_Sales=('Sales', 'mean'),
    Median_Sales=('Sales', 'median'),
    Std_Deviation=('Sales', 'std'),
    Transactions=('Sales', 'count'),
    Avg_Satisfaction=('Customer_Satisfaction', 'mean')
).sort_values(by='Total_Sales', ascending=False)

# =========================================================
# CUSTOMER SEGMENTATION
# =========================================================

print("Generating customer segmentation...")

gender_analysis = df.groupby('Customer_Gender').agg(
    Total_Sales=('Sales', 'sum'),
    Average_Sales=('Sales', 'mean'),
    Transactions=('Sales', 'count'),
    Avg_Satisfaction=('Customer_Satisfaction', 'mean')
)

age_group_analysis = df.groupby('Age_Group').agg(
    Total_Sales=('Sales', 'sum'),
    Average_Sales=('Sales', 'mean'),
    Transactions=('Sales', 'count'),
    Avg_Satisfaction=('Customer_Satisfaction', 'mean')
)

# =========================================================
# STATISTICAL SUMMARY
# =========================================================

print("Generating statistical analysis...")

stats_summary = df[
    ['Sales', 'Customer_Age', 'Customer_Satisfaction']
].describe()

# =========================================================
# CORRELATION ANALYSIS
# =========================================================

print("Generating correlation analysis...")

correlation_analysis = df[
    ['Sales', 'Customer_Age', 'Customer_Satisfaction']
].corr()

# =========================================================
# AUTOMATED INSIGHTS
# =========================================================

print("Generating business insights...")

top_product = product_analysis.index[0]
top_region = regional_analysis.index[0]
top_month = monthly_sales.loc[
    monthly_sales['Total_Sales'].idxmax()
]['Month']

highest_satisfaction_product = product_analysis[
    'Avg_Satisfaction'
].idxmax()

insights = [
    f"Top selling product: {top_product}",
    f"Top performing region: {top_region}",
    f"Highest sales month: {top_month}",
    f"Highest customer satisfaction product: {highest_satisfaction_product}",
    f"Average customer satisfaction: {round(df['Customer_Satisfaction'].mean(), 2)}",
    f"Average sales amount: {round(df['Sales'].mean(), 2)}"
]

insights_df = pd.DataFrame({
    'Business Insights': insights
})

# =========================================================
# CHARTS
# =========================================================

print("Generating charts...")

# Monthly Sales Trend
plt.figure(figsize=(12, 6))
plt.plot(
    monthly_sales['Month'],
    monthly_sales['Total_Sales'],
    marker='o'
)
plt.title('Monthly Sales Trend')
plt.xlabel('Month')
plt.ylabel('Total Sales')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/monthly_sales_trend.png")
plt.close()

# Product Sales
plt.figure(figsize=(10, 6))
product_analysis['Total_Sales'].plot(kind='bar')
plt.title('Product Sales Analysis')
plt.ylabel('Total Sales')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/product_sales.png")
plt.close()

# Regional Sales
plt.figure(figsize=(10, 6))
regional_analysis['Total_Sales'].plot(kind='bar')
plt.title('Regional Sales Analysis')
plt.ylabel('Total Sales')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/regional_sales.png")
plt.close()

# Gender Analysis
plt.figure(figsize=(6, 6))
gender_analysis['Total_Sales'].plot(kind='pie', autopct='%1.1f%%')
plt.title('Sales by Gender')
plt.ylabel('')
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/gender_sales.png")
plt.close()

# =========================================================
# EXPORT TO EXCEL
# =========================================================

print("Exporting Excel report...")

with pd.ExcelWriter(
    OUTPUT_EXCEL,
    engine='xlsxwriter'
) as writer:

    overall_summary.to_excel(
        writer,
        sheet_name='Overall Summary',
        index=False
    )

    monthly_sales.to_excel(
        writer,
        sheet_name='Monthly Sales',
        index=False
    )

    quarterly_sales.to_excel(
        writer,
        sheet_name='Quarterly Sales',
        index=False
    )

    product_analysis.to_excel(
        writer,
        sheet_name='Product Analysis'
    )

    regional_analysis.to_excel(
        writer,
        sheet_name='Regional Analysis'
    )

    gender_analysis.to_excel(
        writer,
        sheet_name='Gender Analysis'
    )

    age_group_analysis.to_excel(
        writer,
        sheet_name='Age Group Analysis'
    )

    stats_summary.to_excel(
        writer,
        sheet_name='Statistical Summary'
    )

    correlation_analysis.to_excel(
        writer,
        sheet_name='Correlation Analysis'
    )

    insights_df.to_excel(
        writer,
        sheet_name='Business Insights',
        index=False
    )

    workbook = writer.book

    # Formatting
    header_format = workbook.add_format({
        'bold': True,
        'bg_color': '#D9E1F2',
        'border': 1
    })

    for sheet_name in writer.sheets:
        worksheet = writer.sheets[sheet_name]

        worksheet.set_column('A:Z', 20)
        

print("\n====================================")
print("ADVANCED REPORT GENERATED SUCCESSFULLY")
print("====================================")

print(f"\nExcel Report: {OUTPUT_EXCEL}")
print(f"Charts Folder: {CHART_DIR}/")

print("\nGenerated Sections:")
print("✓ Overall Summary")
print("✓ Monthly Sales Analysis")
print("✓ Quarterly Sales Analysis")
print("✓ Product Analysis")
print("✓ Regional Analysis")
print("✓ Customer Segmentation")
print("✓ Statistical Summary")
print("✓ Correlation Analysis")
print("✓ Automated Insights")
print("✓ Charts")

print("\nDone.")