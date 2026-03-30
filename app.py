import os
import datetime
import pandas as pd
from dotenv import load_dotenv
from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq

# 1. Load configuration
load_dotenv()

class AgentState(TypedDict):
    invoice_data: str
    analysis: str
    requires_escalation: bool
    history: List[str]

# 2. Initialize LLM
llm = ChatGroq(
    temperature=0, 
    model_name="llama-3.3-70b-versatile",
    groq_api_key=os.getenv("GROQ_API_KEY") 
)

# 3. Core Audit Logic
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

# 4. Workflow Setup (RE-NAMED TO 'app' FOR THE UI)
workflow = StateGraph(AgentState)
workflow.add_node("validator", validate_invoice)
workflow.set_entry_point("validator")
workflow.add_edge("validator", END)

# Crucial: This variable name must be 'app' for ui.py to work
app = workflow.compile()

# 5. Batch Processing Function
def run_batch_audit(file_path: str):
    print(f"--- Starting Batch Audit for {file_path} ---")
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return
        
    df = pd.read_csv(file_path)
    reports = []

    for index, row in df.iterrows():
        raw_data = f"ID: {row['Invoice_ID']}, Vendor: {row['Vendor_Name']}, Amount: ${row['Amount_USD']}, Desc: {row['Description']}"
        
        # Run agent (using the 'app' variable)
        result = app.invoke({"invoice_data": raw_data, "history": []})
        
        status = "ESCALATED" if result['requires_escalation'] else "APPROVED"
        reports.append({
            "Invoice_ID": row['Invoice_ID'],
            "Status": status,
            "Agent_Reasoning": result['analysis']
        })
        print(f"Processed {row['Invoice_ID']}: {status}")

    output_df = pd.DataFrame(reports)
    output_df.to_csv("batch_audit_report.csv", index=False)
    print("\n[SUCCESS] Batch report generated: 'batch_audit_report.csv'")

if __name__ == "__main__":
    run_batch_audit("test_invoices.csv")
