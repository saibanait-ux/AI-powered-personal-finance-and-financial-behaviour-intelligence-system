# ============================================================
# PERSONAL EXPENSE TRACKER WITH DATA VISUALIZATION
# Author: Student Python Project
# ============================================================

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from datetime import date, timedelta


# ------------------------------------------------------------
# 1. CREATE PROJECT FOLDERS
# ------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
IMAGE_DIR = BASE_DIR / "images"
REPORT_DIR = BASE_DIR / "reports"

for folder in [DATA_DIR, OUTPUT_DIR, IMAGE_DIR, REPORT_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

CSV_FILE = DATA_DIR / "sample_expenses.csv"

print("=" * 60)
print("PERSONAL EXPENSE TRACKER WITH DATA VISUALIZATION")
print("=" * 60)


# ------------------------------------------------------------
# 2. CREATE SYNTHETIC EXPENSE DATASET
# ------------------------------------------------------------

def create_sample_dataset():

    np.random.seed(42)

    categories = [
        "Food", "Shopping", "Transport", "Healthcare",
        "Education", "Bills", "Entertainment", "Travel"
    ]

    payment_methods = [
        "UPI", "Cash", "Debit Card", "Credit Card"
    ]

    descriptions = {
        "Food": "Grocery and restaurant expenses",
        "Shopping": "Clothing and online shopping",
        "Transport": "Bus, taxi and fuel expenses",
        "Healthcare": "Medical and pharmacy expenses",
        "Education": "Books and course fees",
        "Bills": "Electricity and internet bills",
        "Entertainment": "Movies and entertainment",
        "Travel": "Travel and trip expenses"
    }

    today = date.today()
    start_date = today - timedelta(days=89)

    records = []

    for i in range(150):

        random_days = np.random.randint(0, 90)

        expense_date = start_date + timedelta(
            days=int(random_days)
        )

        category = np.random.choice(categories)
        amount = np.random.randint(100, 5001)
        payment = np.random.choice(payment_methods)

        records.append({
            "date": expense_date.strftime("%Y-%m-%d"),
            "category": category,
            "amount": amount,
            "payment_method": payment,
            "description": descriptions[category]
        })

    df = pd.DataFrame(records)

    df.to_csv(CSV_FILE, index=False)

    print("\n[1] Synthetic dataset created successfully!")
    print("Total transactions:", len(df))
    print("Dataset location:", CSV_FILE)

    return df


# ------------------------------------------------------------
# 3. LOAD CSV DATA
# ------------------------------------------------------------

def load_expense_data():

    print("\n[2] Loading expense data...")

    df = pd.read_csv(CSV_FILE)

    print("CSV data loaded successfully!")
    print("\nDataset preview:")
    print(df.head())

    return df


# ------------------------------------------------------------
# 4. DATA CLEANING AND DATE CONVERSION
# ------------------------------------------------------------

def clean_expense_data(df):

    print("\n[3] Cleaning expense data...")

    required_columns = [
        "date", "category", "amount",
        "payment_method", "description"
    ]

    missing_columns = [
        col for col in required_columns if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df = df.copy()

    # Remove duplicate transactions
    df = df.drop_duplicates()

    # Convert date column
    df["date"] = pd.to_datetime(
        df["date"], errors="coerce"
    )

    # Convert amount column into numeric values
    df["amount"] = pd.to_numeric(
        df["amount"], errors="coerce"
    )

    # Clean text columns
    for col in ["category", "payment_method", "description"]:
        df[col] = df[col].fillna("").astype(str).str.strip()

    # Remove invalid records
    df = df.dropna(subset=["date", "amount"])

    df = df[
        (df["amount"] > 0) &
        (df["category"] != "") &
        (df["payment_method"] != "")
    ]

    # Standardize text
    df["category"] = df["category"].str.title()
    df["payment_method"] = df["payment_method"].str.title()

    # Create month column
    df["month"] = df["date"].dt.to_period("M").astype(str)

    # Sort transactions by date
    df = df.sort_values("date").reset_index(drop=True)

    print("Data cleaning completed!")
    print("Valid transactions:", len(df))

    return df


# ------------------------------------------------------------
# 5. CATEGORY-WISE EXPENSE ANALYSIS
# ------------------------------------------------------------

def analyze_category_expenses(df):

    print("\n[4] CATEGORY-WISE EXPENSE ANALYSIS")

    category_summary = (
        df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    print(category_summary)

    category_summary.to_csv(
        OUTPUT_DIR / "category_analysis.csv",
        header=["total_spending"]
    )

    highest_category = category_summary.idxmax()
    highest_amount = category_summary.max()

    print("\nHighest spending category:", highest_category)
    print("Amount spent: Rs.", round(highest_amount, 2))

    return category_summary


# ------------------------------------------------------------
# 6. MONTHLY EXPENSE ANALYSIS
# ------------------------------------------------------------

def analyze_monthly_expenses(df):

    print("\n[5] MONTHLY EXPENSE ANALYSIS")

    monthly_summary = (
        df.groupby("month")["amount"]
        .sum()
        .sort_index()
    )

    print(monthly_summary)

    monthly_summary.to_csv(
        OUTPUT_DIR / "monthly_analysis.csv",
        header=["total_spending"]
    )

    print(
        "\nLatest month spending: Rs.",
        round(monthly_summary.iloc[-1], 2)
    )

    return monthly_summary


# ------------------------------------------------------------
# 7. PAYMENT METHOD ANALYSIS
# ------------------------------------------------------------

def analyze_payment_methods(df):

    print("\n[6] PAYMENT METHOD ANALYSIS")

    payment_summary = (
        df.groupby("payment_method")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    print(payment_summary)

    payment_summary.to_csv(
        OUTPUT_DIR / "payment_analysis.csv",
        header=["total_spending"]
    )

    return payment_summary


# ------------------------------------------------------------
# 8. DAILY SPENDING ANALYSIS
# ------------------------------------------------------------

def analyze_daily_spending(df):

    print("\n[7] DAILY SPENDING ANALYSIS")

    daily_summary = (
        df.groupby("date")["amount"]
        .sum()
        .sort_index()
    )

    # Include dates with no transactions
    all_dates = pd.date_range(
        start=df["date"].min(),
        end=df["date"].max(),
        freq="D"
    )

    daily_summary = daily_summary.reindex(
        all_dates, fill_value=0
    )

    total_expenses = df["amount"].sum()
    average_daily = daily_summary.mean()

    print("Total expenses: Rs.", round(total_expenses, 2))
    print(
        "Average daily spending: Rs.",
        round(average_daily, 2)
    )

    daily_summary.to_csv(
        OUTPUT_DIR / "daily_analysis.csv",
        header=["daily_spending"]
    )

    return daily_summary, average_daily


# ------------------------------------------------------------
# 9. GENERATE FINANCIAL SUMMARY
# ------------------------------------------------------------

def generate_expense_summary(
    df,
    category_summary,
    monthly_summary,
    average_daily
):

    total_expenses = df["amount"].sum()

    total_transactions = len(df)

    average_transaction = df["amount"].mean()

    highest_transaction = df["amount"].max()

    highest_category = category_summary.idxmax()

    latest_month = monthly_summary.index[-1]

    latest_month_spending = monthly_summary.iloc[-1]

    print("\n" + "=" * 60)
    print("FINAL FINANCIAL SUMMARY")
    print("=" * 60)

    print("Total Expenses: Rs.", round(total_expenses, 2))
    print("Total Transactions:", total_transactions)

    print(
        "Average Transaction: Rs.",
        round(average_transaction, 2)
    )

    print(
        "Highest Single Expense: Rs.",
        round(highest_transaction, 2)
    )

    print("Highest Spending Category:", highest_category)

    print(
        "Average Daily Spending: Rs.",
        round(average_daily, 2)
    )

    print("Latest Month:", latest_month)

    print(
        "Latest Month Spending: Rs.",
        round(latest_month_spending, 2)
    )

    return {
        "total_expenses": total_expenses,
        "total_transactions": total_transactions,
        "average_transaction": average_transaction,
        "highest_transaction": highest_transaction,
        "highest_category": highest_category,
        "average_daily": average_daily,
        "latest_month": latest_month,
        "latest_month_spending": latest_month_spending
    }


# ------------------------------------------------------------
# 10. CATEGORY BAR CHART
# ------------------------------------------------------------

def create_category_chart(category_summary):

    plt.figure(figsize=(10, 6))

    category_summary.plot(
        kind="bar",
        color="skyblue",
        edgecolor="black"
    )

    plt.title("Category-Wise Expense Analysis")
    plt.xlabel("Expense Category")
    plt.ylabel("Amount (Rs.)")

    plt.xticks(rotation=35)
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        IMAGE_DIR / "category_chart.png",
        dpi=150
    )

    plt.close()

    print("Category chart saved successfully!")


# ------------------------------------------------------------
# 11. MONTHLY SPENDING LINE CHART
# ------------------------------------------------------------

def create_monthly_chart(monthly_summary):

    plt.figure(figsize=(10, 6))

    plt.plot(
        monthly_summary.index,
        monthly_summary.values,
        marker="o",
        linewidth=2,
        color="green"
    )

    plt.title("Monthly Spending Trend")
    plt.xlabel("Month")
    plt.ylabel("Total Spending (Rs.)")

    plt.xticks(rotation=30)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        IMAGE_DIR / "monthly_trend.png",
        dpi=150
    )

    plt.close()

    print("Monthly trend chart saved successfully!")


# ------------------------------------------------------------
# 12. PAYMENT METHOD PIE CHART
# ------------------------------------------------------------

def create_payment_chart(payment_summary):

    plt.figure(figsize=(8, 8))

    plt.pie(
        payment_summary.values,
        labels=payment_summary.index,
        autopct="%1.1f%%",
        startangle=90
    )

    plt.title("Payment Method Expense Distribution")
    plt.tight_layout()

    plt.savefig(
        IMAGE_DIR / "payment_method_chart.png",
        dpi=150
    )

    plt.close()

    print("Payment method chart saved successfully!")


# ------------------------------------------------------------
# 13. DAILY SPENDING TREND CHART
# ------------------------------------------------------------

def create_daily_chart(daily_summary):

    plt.figure(figsize=(12, 6))

    plt.plot(
        daily_summary.index,
        daily_summary.values,
        color="orange",
        linewidth=1.5
    )

    plt.title("Daily Spending Trend")
    plt.xlabel("Date")
    plt.ylabel("Daily Spending (Rs.)")

    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        IMAGE_DIR / "daily_spending_trend.png",
        dpi=150
    )

    plt.close()

    print("Daily spending chart saved successfully!")


# ------------------------------------------------------------
# 14. GENERATE FINANCIAL REPORT
# ------------------------------------------------------------

def generate_financial_report(summary):

    report_path = REPORT_DIR / "financial_report.txt"

    with open(report_path, "w", encoding="utf-8") as file:

        file.write("=" * 50 + "\n")
        file.write("PERSONAL EXPENSE FINANCIAL REPORT\n")
        file.write("=" * 50 + "\n\n")

        file.write(
            f"Total Expenses: Rs. {summary['total_expenses']:.2f}\n"
        )

        file.write(
            f"Total Transactions: {summary['total_transactions']}\n"
        )

        file.write(
            f"Average Transaction: Rs. "
            f"{summary['average_transaction']:.2f}\n"
        )

        file.write(
            f"Highest Transaction: Rs. "
            f"{summary['highest_transaction']:.2f}\n"
        )

        file.write(
            f"Highest Spending Category: "
            f"{summary['highest_category']}\n"
        )

        file.write(
            f"Average Daily Spending: Rs. "
            f"{summary['average_daily']:.2f}\n"
        )

        file.write(
            f"Latest Month: {summary['latest_month']}\n"
        )

        file.write(
            f"Latest Month Spending: Rs. "
            f"{summary['latest_month_spending']:.2f}\n"
        )

        file.write("\nReport generated successfully.\n")

    print("\nFinancial report generated!")
    print("Location:", report_path)


# ------------------------------------------------------------
# 15. MAIN APPLICATION
# ------------------------------------------------------------

def main():

    # Create synthetic dataset
    create_sample_dataset()

    # Load dataset
    df = load_expense_data()

    # Clean dataset
    df = clean_expense_data(df)

    # Perform expense analysis
    category_summary = analyze_category_expenses(df)

    monthly_summary = analyze_monthly_expenses(df)

    payment_summary = analyze_payment_methods(df)

    daily_summary, average_daily = analyze_daily_spending(df)

    # Generate financial summary
    summary = generate_expense_summary(
        df,
        category_summary,
        monthly_summary,
        average_daily
    )

    # Generate charts
    print("\n[8] GENERATING VISUALIZATION CHARTS")

    create_category_chart(category_summary)
    create_monthly_chart(monthly_summary)
    create_payment_chart(payment_summary)
    create_daily_chart(daily_summary)

    # Generate report
    print("\n[9] GENERATING FINANCIAL REPORT")

    generate_financial_report(summary)

    # Final message
    print("\n" + "=" * 60)
    print("PROJECT EXECUTION COMPLETED SUCCESSFULLY!")
    print("=" * 60)

    print("\nGenerated folders:")
    print("1. data/     - Expense dataset")
    print("2. outputs/  - Analysis CSV files")
    print("3. images/   - Visualization charts")
    print("4. reports/  - Financial report")

    print("\nThank you for using Personal Expense Tracker!")


# ------------------------------------------------------------
# RUN APPLICATION
# ------------------------------------------------------------

if __name__ == "__main__":
    main()
  
