from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
import os

os.environ["GROQ_API_KEY"] = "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"   # ← Paste your Groq key

llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.3)

def explain_anomaly(row):
    prompt = ChatPromptTemplate.from_template(
        """You are a maintenance engineer. Explain this anomaly in simple terms and suggest action.
        
        Machine: {machine}
        Temperature: {temp}°C
        Dust Level: {dust}
        Vibration: {vib}
        Humidity: {hum}
        
        Give a short explanation and recommended action."""
    )
    
    chain = prompt | llm
    response = chain.invoke({
        "machine": row.get('machine_id', 'Unknown'),
        "temp": row.get('temperature', 'N/A'),
        "dust": row.get('dust_level', 'N/A'),
        "vib": row.get('vibration', 'N/A'),
        "hum": row.get('humidity', 'N/A')
    })
    return response.content