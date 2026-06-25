# PII Defense Core

# agents/security_agent.py
import os
import textwrap
from groq import Groq
from app.agents.prompts.security_prompt import SECURITY_SYSTEM_PROMPT
from app.config.config import settings

# Initialize the central client using the environment variable
from app.config.groq_client import client
def run_security_agent(user_query: str, context_summary: str | None = None) -> str:
    """
    Guardrail Agent: Validates employee profile lookup and blocks unauthorized PII leaks.
    Enforces strict 0.0 temperature and 100 max tokens per configuration table.
    """
    system_prompt = SECURITY_SYSTEM_PROMPT
    if context_summary:
        system_prompt += f"\n\nContext Summary of previous conversation:\n{context_summary}"

    completion = client.chat.completions.create(
        model=settings.GROQ_MODEL_ID,  # Maximum rule compliance
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query}
        ],
        temperature=0.0,   # Maximum rule compliance
        top_p=0.1,         # Explores only highly deterministic tokens
        max_tokens=100     # Hard ceiling for precise, secure answers
    )
    
    raw_output = completion.choices[0].message.content.strip()
    
    # Text formatter to handle the single-line output issue in terminal or UI
    wrapped_output = "\n".join([textwrap.fill(line, width=85) for line in raw_output.split('\n')])
    return wrapped_output