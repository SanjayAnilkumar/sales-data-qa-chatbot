from pathlib import Path
import os
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from src.data_processor import load_sales_csv, validate_and_prepare, DatasetError
from src.query_planner import create_query_plan, PlannerError
from src.query_engine import execute_query_plan, QueryPlanError
from src.ai_service import explain_result, GroqServiceError

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
st.set_page_config(page_title="Sales Data Q&A", page_icon="📊", layout="wide")

st.title("📊 Sales Data Q&A Chatbot")
st.caption("Ask questions about sales data in plain English. Pandas calculates every number; Groq interprets and explains.")

@st.cache_data(show_spinner=False)
def load_sample():
    return load_sales_csv(ROOT / "data" / "sales_transactions.csv")

with st.sidebar:
    st.header("Dataset")
    uploaded = st.file_uploader("Upload a sales CSV", type=["csv"])
    st.caption("Required columns: order_id, order_date, region, product_category, units, unit_price, salesperson")
    st.divider()
         
try:
    if uploaded is not None:
        df = validate_and_prepare(pd.read_csv(uploaded))
        source_label = uploaded.name
    else:
        df = load_sample()
        source_label = "Sample dataset"
except (DatasetError, pd.errors.ParserError, UnicodeDecodeError, ValueError) as exc:
    st.error(f"Could not load this dataset: {exc}")
    st.stop()

revenue = float(df["revenue"].sum())
orders = int(df["order_id"].nunique())
units = int(df["units"].sum())
avg_order = revenue / orders if orders else 0
st.caption(f"Using: **{source_label}** · {len(df):,} rows")
c1,c2,c3,c4 = st.columns(4)
with c1:
    with st.container(border=True):
        st.metric("Total revenue", f"₹{revenue:,.2f}")

with c2:
    with st.container(border=True):
        st.metric("Orders", f"{orders:,}")

with c3:
    with st.container(border=True):
        st.metric("Units sold", f"{units:,}")

with c4:
    with st.container(border=True):
        st.metric("Average order value", f"₹{avg_order:,.2f}")

left,right=st.columns([1,1])
with left:
    st.subheader("Revenue by region")
    region_chart = df.groupby("region", as_index=False)["revenue"].sum()
    st.bar_chart(region_chart, x="region", y="revenue",x_label="Region", y_label="Revenue (₹)")
with right:
    st.subheader("Revenue by product category")
    category_chart = df.groupby("product_category", as_index=False)["revenue"].sum()
    st.bar_chart(category_chart, x="product_category", y="revenue",x_label="Product category", y_label="Revenue (₹)")

with st.expander("Preview and data quality"):
    st.dataframe(df.head(20), width="stretch")
    st.write({"Rows": len(df), "Columns": len(df.columns), "Duplicate order IDs": int(df["order_id"].duplicated().sum()), "Date range": f"{df.order_date.min().date()} to {df.order_date.max().date()}"})

st.divider()
st.subheader("Ask a question")
st.caption("Try: Which region generated the most revenue?")
if "messages" not in st.session_state:
    st.session_state.messages=[]
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("table") is not None:
            st.dataframe(pd.DataFrame(msg["table"]), width="stretch")
        if msg.get("plan") is not None:
            with st.expander("View query plan"):
                st.json(msg["plan"])
        if msg.get("followups"):
            st.markdown("**Try next:**")
            for question in msg["followups"]:
                st.markdown(f"- {question}")

question=st.chat_input("e.g. Which region generated the highest revenue in March 2025?")
if question:
    st.session_state.messages.append({"role":"user","content":question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        api_key = None
        try:
            api_key = st.secrets.get("GROQ_API_KEY", None)
        except Exception:
            pass
        api_key = api_key or os.getenv("GROQ_API_KEY")
        if not api_key:
            answer="Groq API key is not configured. Add GROQ_API_KEY to your local .env file or Streamlit Cloud Secrets."
            st.warning(answer)
            st.session_state.messages.append({"role":"assistant","content":answer})
        else:
            try:
                with st.spinner("Understanding your question and calculating with Pandas..."):
                    plan=create_query_plan(question, df.columns.tolist(), api_key)
                    result=execute_query_plan(df, plan)
                    explanation, followups=explain_result(question, result, api_key)
                st.markdown(explanation)
                if result.table is not None and not result.table.empty:
                    st.dataframe(result.table, width="stretch")
                elif result.value is not None:
                    st.metric("Calculated result", str(result.value))
                with st.expander("View query plan"):
                    st.json(plan)
                st.markdown("**Try next:**")
                for item in followups:
                    st.markdown(f"- {item}")
                st.session_state.messages.append({"role":"assistant","content":explanation,"table":result.table.to_dict(orient="records") if result.table is not None else None,"plan":plan,"followups":followups})
            except (PlannerError, QueryPlanError, GroqServiceError) as exc:
                answer=f"I couldn't safely answer that question: {exc}"
                st.error(answer)
                st.session_state.messages.append({"role":"assistant","content":answer})
            except Exception as exc:
                answer="Something went wrong while processing the request. Check the API configuration and application logs."
                st.error(answer)
                st.session_state.messages.append({"role":"assistant","content":answer})
