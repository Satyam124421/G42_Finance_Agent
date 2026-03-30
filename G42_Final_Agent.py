import os
import streamlit as st
from dotenv import load_dotenv
from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq

# 1. SETUP & CONFIG
load_dotenv()

class AgentState(TypedDict):
    invoice_data: str
    analysis: str
    requires_escalation: bool
    history: List[str]

# Initialize LLM
llm = ChatGroq(
    temperature=0, 
    model_name="llama-3.3-70b-versatile",
    groq_api_key=os.getenv("GROQ_API_KEY") 
)

# 2. AGENT LOGIC
def validate_invoice(state: AgentState):
    prompt = (
        "You are a G42 Financial Intelligence Agent. Analyze this invoice: "
        f"{state['invoice_data']}. Identify risk flags (Unknown Vendor, High Value, etc.) "
        "and start with 'ESCALATION REQUIRED' if risk is high."
    )
    response = llm.invoke(prompt)
    content = response.content
    needs_human = "ESCALATION REQUIRED" in content.upper()
    return {"analysis": content, "requires_escalation": needs_human}

# 3. COMPILE WORKFLOW
workflow = StateGraph(AgentState)
workflow.add_node("validator", validate_invoice)
workflow.set_entry_point("validator")
workflow.add_edge("validator", END)
agent_brain = workflow.compile()

# 4. STREAMLIT UI
st.set_page_config(page_title="G42 Financial Intelligence Agent", layout="wide")
st.title("🤖 G42 Financial Intelligence Agent")
st.info("Status: Production-Ready | Architecture: LangGraph + Llama-3.3")

invoice_input = st.text_area("Paste Invoice Data Here:", 
    "Invoice #1002: $45,000 for Cloud Services. Vendor: Unknown. Date: 2024-05-12.")

if st.button("Run Financial Audit"):
    with st.spinner("Agent is analyzing..."):
        # Run Agent
        result = agent_brain.invoke({"invoice_data": invoice_input, "history": []})
        
        # UI Feedback
        if result['requires_escalation']:
            st.error("⚠️ ESCALATION REQUIRED: HIGH RISK DETECTED")
        else:
            st.success("✅ VALIDATION PASSED")
            
        st.markdown("### Audit Reasoning")
        st.write(result['analysis'])
        
        # Audit Log (G42 Traceability)
        with st.expander("View Technical Traceability"):
            st.json(result)
