from app.config.groq_client import client
from app.config.config import settings

def summarize_history(chat_history: list) -> str:
    if not chat_history:
        return ""
    
    # Format the chat history into a string
    formatted_history = "\n".join([f"{msg['role']}: {msg['content']}" for msg in chat_history])
    
    # Prompt the LLM to summarize
    prompt = f"Summarize the following chat history briefly to keep context (max 100 words). CRITICAL: Retain specific details like the user's name, employee ID, project, and the exact issue they are facing. Do not omit names.\n\n{formatted_history}"
    
    completion = client.chat.completions.create(
        model=settings.GROQ_MODEL_ID,
        messages=[
            {"role": "system", "content": "You are a helpful assistant that summarizes chat history concisely."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.5,
        max_tokens=150
    )
    return completion.choices[0].message.content.strip()


def generate_title(message: str) -> str:
    if not message:
        return "New Conversation"
    
    prompt = f"Generate an extremely concise title (maximum 4-5 words) summarizing this message: '{message}'. Respond with ONLY the title itself. No quotation marks, no prefixes (like 'Title:'), and no trailing punctuation."
    
    try:
        completion = client.chat.completions.create(
            model=settings.GROQ_MODEL_ID,
            messages=[
                {"role": "system", "content": "You are a helpful assistant that generates concise chat titles."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            top_p=0.2,
            max_tokens=30
        )
        title = completion.choices[0].message.content.strip().strip('"').strip("'").strip()
        return title or "New Conversation"
    except Exception:
        # Fallback to message slice on failure
        return message[:50].strip() or "New Conversation"
