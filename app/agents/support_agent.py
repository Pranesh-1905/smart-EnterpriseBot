# Friendly CoT Communicator
# agents/support_agent.py
import re
import textwrap
from groq import Groq
from app.agents.prompts.general_support_prompt import SUPPORT_CoT_SYSTEM_PROMPT

# Initialize the central client using the environment variable
from app.config.groq_client import client
def run_support_agent(user_query: str, chat_history: list | None = None) -> str:
    """
    Support Agent: Handles greetings and administrative onboarding FAQs using CoT.
    Enforces 0.5 temperature, 0.6 top_p, and 350 max tokens per configuration table.
    """
    messages = [{"role": "system", "content": SUPPORT_CoT_SYSTEM_PROMPT}]
    if chat_history:
        messages.extend(chat_history)
    messages.append({"role": "user", "content": user_query})

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",  # Best for understanding human intent and CoT breakdown
        messages=messages,
        temperature=0.5,   # Moderate creativity for a warm and welcoming tone
        top_p=0.6,         # Balanced distribution for dynamic conversational style
        max_tokens=700     # Strict ceiling as per the setup requirement
    )
    
    raw_output = completion.choices[0].message.content
    response_match = re.search(r'<response>(.*?)</response>', raw_output, re.DOTALL)
    
    if response_match:
        return response_match.group(1).strip()
    
    # backup for clean output
    return raw_output.replace("<response>", "").replace("</response>", "").strip()
    