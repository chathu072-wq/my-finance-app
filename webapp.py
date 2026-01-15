import streamlit as st
import pandas as pd
from datetime import datetime
import os

# --- CONFIGURATION ---
DB_PATH = "Database.xlsx"

st.set_page_config(page_title="Finance Pro Web", layout="centered")

# CSS - පෙනුම ලස්සන කිරීමට
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stButton>button { width: 100%; border-radius: 5px; height: 3em; background-color: #27ae60; color: white; }
    .reportview-container .main .block-container { padding-top: 2rem; }
    </style>
    """, unsafe_allow_html=True)

st.title("📊 Finance Pro")
st.subheader("Wijewardana Hall Photocopy Center")

# --- Functions ---
def get_data(m_y):
    if os.path.exists(DB_PATH):
        try:
            xls = pd.ExcelFile(DB_PATH)
            if m_y in xls.sheet_names:
                return pd.read_excel(xls, sheet_name=m_y)
        except: pass
    return pd.DataFrame(columns=['Date', 'Sale', 'Expense', 'Bank', 'Balance', 'Description'])

def save_to_excel(row_d, m_y):
    if os.path.exists(DB_PATH):
        sheets = pd.read_excel(DB_PATH, sheet_name=None)
        if m_y in sheets:
            df = sheets[m_y]
            # පවතින දින ඇත්නම් යාවත්කාලීන කිරීම
            if row_d['Date'] in df['Date'].values:
                df.loc[df['Date'] == row_d['Date'], ['Sale','Expense','Bank','Balance','Description']] = [row_d['Sale'], row_d['Expense'], row_d['Bank'], row_d['Balance'], row_d['Description']]
            else:
                df = pd.concat([df, pd.DataFrame([row_d])], ignore_index=True)
            sheets[m_y] = df
        else:
            sheets[m_y] = pd.DataFrame([row_d])
    else:
        sheets = {m_y: pd.DataFrame([row_d])}
    
    with pd.ExcelWriter(DB_PATH) as writer:
        for sn, data in sheets.items():
            data.to_excel(writer, sheet_name=sn, index=False)

# --- UI Layout ---
selected_date = st.date_input("දිනය තෝරන්න (Select Date)", datetime.now())
m_y = selected_date.strftime('%B-%Y')
dt_s = selected_date.strftime('%Y-%m-%d')

# පවතින දත්ත කියවීම
df = get_data(m_y)
existing_row = df[df['Date'] == dt_s]

# Input Fields
col1, col2 = st.columns(2)
with col1:
    sale = st.number_input("Sale (රු.)", value=float(existing_row.iloc[0]['Sale']) if not existing_row.empty else 0.0)
with col2:
    expense = st.number_input("Expense (රු.)", value=float(existing_row.iloc[0]['Expense']) if not existing_row.empty else 0.0)

bank = st.number_input("Bank Deposit (රු.)", value=float(existing_row.iloc[0]['Bank']) if not existing_row.empty else 0.0)
balance = sale - expense
st.info(f"අද දින ඉතිරිය (Balance): Rs. {balance:,.2f}")

# Expense Breakdown (සරලව Text area එකක් ලෙස)
description = st.text_area("වියදම් විස්තරය (Description)", value=str(existing_row.iloc[0]['Description']) if not existing_row.empty and str(existing_row.iloc[0]['Description']) != 'nan' else "")

if st.button("SAVE DATA"):
    new_data = {
        'Date': dt_s, 'Sale': sale, 'Expense': expense, 
        'Bank': bank, 'Balance': balance, 'Description': description
    }
    save_to_excel(new_data, m_y)
    st.success("දත්ත සාර්ථකව ගබඩා විය! (Data Saved Successfully)")

# --- Summary ---
st.divider()
st.write(f"### {m_y} මාසයේ වාර්තාව")
current_month_df = get_data(m_y)
if not current_month_df.empty:
    st.dataframe(current_month_df[['Date', 'Sale', 'Expense', 'Balance']], use_container_width=True)
    
    m_s = current_month_df['Sale'].sum()
    m_e = current_month_df['Expense'].sum()
    st.metric("මුළු විකුණුම් (Total Sale)", f"Rs. {m_s:,.2f}")
    st.metric("මුළු වියදම් (Total Expense)", f"Rs. {m_e:,.2f}")
else:
    st.write("මෙම මාසය සඳහා තවමත් දත්ත ඇතුළත් කර නැත.")