# Friendly CoT Communicator
# agents/support_agent.py
import re
import textwrap
from groq import Groq
from app.agents.prompts.general_support_prompt import SUPPORT_CoT_SYSTEM_PROMPT

from app.config.config import settings
from app.config.groq_client import client

def run_support_agent(user_query: str, context_summary: str | None = None) -> str:
    """
    Support Agent: Handles greetings and administrative onboarding FAQs using CoT.
    Enforces 0.5 temperature, 0.6 top_p, and 350 max tokens per configuration table.
    """
    system_prompt = SUPPORT_CoT_SYSTEM_PROMPT
    if context_summary:
        system_prompt += f"\n\nContext Summary of previous conversation:\n{context_summary}"

    completion = client.chat.completions.create(
        model=settings.GROQ_MODEL_ID,  # Best for understanding human intent and CoT breakdown
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query}
        ],
        temperature=0.5,   # Moderate creativity for a warm and welcoming tone
        top_p=0.6,         # Balanced distribution for dynamic conversational style
        max_tokens=700     # Strict ceiling as per the setup requirement
    )
    
    raw_output = completion.choices[0].message.content
    response_match = re.search(r'<response>(.*?)</response>', raw_output, re.DOTALL)
    if response_match:
        return response_match.group(1).strip()
    
    # Extract response from "Response:" or "**Response:**" format
    response_match = re.search(r'(?:\*\*Response:\*\*|\*\*Response\*\*|Response:)\s*(.*)', raw_output, re.DOTALL | re.IGNORECASE)
    if response_match:
        return response_match.group(1).strip()
    
    # If the LLM forgot "Response:" but used "Thinking Process:", take the last double-newline block
    if "Thinking Process:" in raw_output:
        parts = raw_output.split("\n\n")
        if len(parts) > 1:
            return parts[-1].strip()
            
    # backup for clean output
    return raw_output.replace("<response>", "").replace("</response>", "").strip()
    