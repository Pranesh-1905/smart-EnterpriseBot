# Conveyance & Budget Analyzer
# agents/finance_agent.py
import os
import textwrap
from groq import Groq
from app.agents.prompts.finance_prompt import FINANCE_SYSTEM_PROMPT
from app.config.config import settings
from app.config.groq_client import client

def run_finance_agent(user_query: str, context_summary: str | None = None) -> str:
    """
    Finance Agent: Computes mileage and travel allowance claims based on corporate policies.
    Enforces 0.1 temperature and 250 max tokens per configuration table.
    """
    system_prompt = FINANCE_SYSTEM_PROMPT
    if context_summary:
        system_prompt += f"\n\nContext Summary of previous conversation:\n{context_summary}"

    completion = client.chat.completions.create(
        model=settings.GROQ_MODEL_ID,  # Highly efficient for numeric/ReAct flow tasks
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query}
        ],
        temperature=0.1,   # Fixed low temperature for deterministic mathematical calculations
        top_p=0.2,         # Controls token selection strictly for accuracy
        max_tokens=250     # Standard constraint as specified in the configuration
    )

    
    raw_output = completion.choices[0].message.content.strip()
    
    # Format the layout to avoid single-line scrolling issues in Jupyter or terminal
    wrapped_output = "\n".join([textwrap.fill(line, width=85) for line in raw_output.split('\n')])
    return wrapped_output