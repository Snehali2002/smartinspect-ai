import streamlit as st
import pandas as pd
import tempfile
import os
from pipeline.ingest import load_data
from pipeline.preprocess import preprocess_data
from pipeline.detect import detect_defects
from pipeline.rca import run_rca
from pipeline.report import generate_pdf_report
from vectorstore.embeddings import init_vectorstore, store_defects

st.set_page_config(
    page_title="SmartInspect AI",
    page_icon="🔍",
    layout="wide"
)

st.title("🔍 SmartInspect AI – Quality Report Automation")
st.markdown("Upload your inspection data to automatically detect defects, identify root causes, and generate a PDF report.")

# Sidebar config
with st.sidebar:
    st.header("⚙️ Configuration")
    openai_key = st.text_input("OpenAI API Key", type="password", value=os.getenv("OPENAI_API_KEY", ""))
    severity_filter = st.multiselect(
        "Filter by Severity",
        ["low", "medium", "high"],
        default=["low", "medium", "high"]
    )
    st.markdown("---")
    st.info("Supports CSV or JSON inspection data files.")

# File upload
uploaded_file = st.file_uploader("📂 Upload Inspection Data", type=["csv", "json"])

if uploaded_file and openai_key:
    os.environ["OPENAI_API_KEY"] = openai_key

    with st.spinner("Loading data..."):
        df = load_data(uploaded_file)

    st.subheader("📋 Raw Data Preview")
    st.dataframe(df.head(20), use_container_width=True)

    with st.spinner("Preprocessing data..."):
        clean_df = preprocess_data(df)
    st.success(f"✅ Preprocessed {len(clean_df)} records")

    if st.button("🚀 Run Inspection Pipeline", type="primary"):

        # Step 1: Defect Detection
        with st.spinner("🔎 Detecting defects with AI..."):
            defects = detect_defects(clean_df)

        # Filter by severity
        filtered_defects = [d for d in defects if d.get("severity") in severity_filter]

        st.subheader("⚠️ Detected Defects")
        if filtered_defects:
            defect_df = pd.DataFrame(filtered_defects)
            st.dataframe(defect_df, use_container_width=True)

            # Severity breakdown
            col1, col2, col3 = st.columns(3)
            for col, sev, color in zip(
                [col1, col2, col3],
                ["high", "medium", "low"],
                ["🔴", "🟡", "🟢"]
            ):
                count = len([d for d in filtered_defects if d.get("severity") == sev])
                col.metric(f"{color} {sev.capitalize()}", count)
        else:
            st.success("No defects found matching the selected severity filters.")

        # Step 2: Root Cause Analysis
        with st.spinner("🧠 Running root cause analysis..."):
            vectorstore = init_vectorstore()
            rca_results = run_rca(filtered_defects, vectorstore)

        st.subheader("🔬 Root Cause Analysis")
        for i, result in enumerate(rca_results):
            with st.expander(f"Defect #{i+1} – {result.get('defect_type', 'Unknown')} ({result.get('severity', '')})"):
                st.markdown(f"**Root Cause:** {result.get('root_cause', 'N/A')}")
                st.markdown(f"**Recommendation:** {result.get('recommendation', 'N/A')}")

        # Step 3: Store defects in vectorstore for future reference
        store_defects(vectorstore, filtered_defects, rca_results)

        # Step 4: Generate PDF Report
        with st.spinner("📄 Generating PDF report..."):
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                report_path = tmp.name
            generate_pdf_report(filtered_defects, rca_results, report_path)

        st.success("✅ Report generated!")
        with open(report_path, "rb") as f:
            st.download_button(
                label="📥 Download PDF Report",
                data=f,
                file_name="smartinspect_report.pdf",
                mime="application/pdf"
            )

elif uploaded_file and not openai_key:
    st.warning("Please enter your OpenAI API key in the sidebar to proceed.")
