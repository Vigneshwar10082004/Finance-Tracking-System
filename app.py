import streamlit as st
import pandas as pd
import plotly.express as px
from db import add_expense, get_expenses, delete_expense
from datetime import date
from dotenv import load_dotenv
from ai_module import generate_insights
from db import init_db
init_db()


# Load environment variables
load_dotenv()
st.set_page_config(page_title="Personal Finance Tracker", layout="wide")
st.title("💰 Personal Finance Tracker")

# --------------------------
# Load / Session State
# --------------------------
if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame(get_expenses(), columns=["ID", "Date", "Category", "Amount", "Note"])

def reload_data():
    """Reload DB data into session state"""
    st.session_state.df = pd.DataFrame(get_expenses(), columns=["ID", "Date", "Category", "Amount", "Note"])

# --------------------------
# Add Expense Form
# --------------------------
st.subheader("Add New Expense")
with st.form("expense_form", clear_on_submit=True):
    date_input_val = st.date_input("Date")
    category = st.selectbox("Category", [
        "Food", "Transport", "Shopping", "Bills",
        "Entertainment", "Health", "Others"
    ])
    amount = st.number_input("Amount (₹)", min_value=1.0, step=0.5)
    note = st.text_input("Note (optional)")
    submitted = st.form_submit_button("Add Expense")

if submitted:
    add_expense(str(date_input_val), category, amount, note)
    st.success("Expense added!")
    reload_data()

# --------------------------
# Display Expenses Table with Smooth Delete
# --------------------------
def display_expenses_table():
    st.subheader("All Expenses")
    df = st.session_state.df
    if df.empty:
        st.info("No expenses added yet.")
        return

    # Track if a deletion happened
    deleted = False

    for index, row in df.iterrows():
        cols = st.columns([1,2,2,2,3,1])
        cols[0].write(row['ID'])
        cols[1].write(row['Date'])
        cols[2].write(row['Category'])
        cols[3].write(f"₹{row['Amount']}")
        cols[4].write(row['Note'])
        if cols[5].button("Delete", key=f"delete_{row['ID']}"):
            # Delete from DB and session state immediately
            delete_expense(row['ID'])
            st.session_state.df = st.session_state.df[st.session_state.df['ID'] != row['ID']]
            st.success(f"Deleted expense ID {row['ID']}")
            deleted = True
            break  # exit loop to prevent stale row from rendering

    if deleted:
        # stop rendering stale table and re-render
        return

display_expenses_table()

# --------------------------
# Filters
# --------------------------
st.subheader("Filters")
df = st.session_state.df
if not df.empty and pd.to_datetime(df['Date'], errors='coerce').notna().any():
    start_default = pd.to_datetime(df['Date']).min().date()
    end_default = pd.to_datetime(df['Date']).max().date()
else:
    start_default = date.today()
    end_default = date.today()

start_date = st.date_input("Start Date", value=start_default)
end_date = st.date_input("End Date", value=end_default)
categories = df['Category'].unique().tolist() if not df.empty else []
selected_categories = st.multiselect("Select Categories", categories, default=categories)

# --------------------------
# Filtered Expenses
# --------------------------
if not df.empty:
    filtered_df = df.copy()
    filtered_df['Date'] = pd.to_datetime(filtered_df['Date'], errors='coerce')
    filtered_df = filtered_df[
        (filtered_df['Category'].isin(selected_categories)) &
        (filtered_df['Date'].notna()) &
        (filtered_df['Date'].dt.date >= start_date) &
        (filtered_df['Date'].dt.date <= end_date)
    ]
else:
    filtered_df = pd.DataFrame(columns=df.columns)

st.subheader("Filtered Expenses")
st.dataframe(filtered_df, use_container_width=True)

# --------------------------
# Charts
# --------------------------
st.subheader("💹 Expense Visualizations")
if not filtered_df.empty:
    pie_chart = px.pie(filtered_df, names='Category', values='Amount', title='Spending by Category')
    st.plotly_chart(pie_chart, use_container_width=True)

    time_chart_data = filtered_df.groupby('Date')['Amount'].sum().reset_index()
    bar_chart = px.bar(time_chart_data, x='Date', y='Amount', title='Daily Spending Over Time')
    st.plotly_chart(bar_chart, use_container_width=True)
else:
    st.info("No data for selected filters")

# --------------------------
# AI Insights
# --------------------------
st.subheader("🤖 AI Insights")
if st.button("Generate AI Insights"):
    with st.spinner("Analyzing your expenses..."):
        insights_text = generate_insights(filtered_df)
    st.success("Insights generated!")
    st.write(insights_text)
