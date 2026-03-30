import streamlit as st
import app as agent_backend # Import the entire file to avoid cache issues

# Link the compiled agent from your app.py
agent_app = agent_backend.app 

st.set_page_config(page_title="G42 Financial Intelligence Agent", layout="wide")

st.title("🤖 G42 Financial Intelligence Agent")
st.subheader("Enterprise Audit & Treasury Validation")

# Input Section
invoice_input = st.text_area("Paste Invoice Data Here:", 
    "Invoice #1002: $45,000 for Cloud Services. Vendor: Unknown. Date: 2024-05-12.")

if st.button("Run Financial Audit"):
    with st.spinner("Analyzing with Llama-3.3-70B..."):
        try:
            # Run your actual LangGraph agent using the new reference
            result = agent_app.invoke({"invoice_data": invoice_input, "history": []})
            
            # Display Results
            if result['requires_escalation']:
                st.error("⚠️ ESCALATION REQUIRED")
            else:
                st.success("✅ VALIDATION PASSED")
                
            st.markdown("### Audit Summary")
            st.write(result['analysis'])
            
            # Show Traceability (The log for G42 compliance)
            with st.expander("View Technical Audit Log"):
                st.code(f"Status: {result.get('requires_escalation')}\nData: {invoice_input}")
        
        except Exception as e:
            st.error(f"Error running agent: {e}")
