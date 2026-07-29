import tiktoken
import json

# Simulating a large document with a few relevant sentences hidden inside
FILLER_1 = "This is generic filler text about quarterly goals and standard operational procedures without mentioning specific items. " * 2500
RELEVANT_1 = "During the recent assessment, we found that Item_42 showed a 34% increase in performance during Q3 testing. "
FILLER_2 = "More generic text about marketing initiatives and budget allocations for the upcoming fiscal year. " * 2500
RELEVANT_2 = "Furthermore, findings for Item_42 indicate the anomaly was caused by a caching issue in the main database cluster. "
LARGE_DOCUMENT = FILLER_1 + RELEVANT_1 + FILLER_2 + RELEVANT_2

# Simulating a long conversation history
CONVERSATION_HISTORY = [
    {"role": "user", "content": "Hello, can you help me?"},
    {"role": "assistant", "content": "Yes, I can help you with your tasks."},
] * 50

# Simulating massive raw tool outputs (e.g., raw JSON from a database or search API)
RAW_TOOL_OUTPUT = [
    {
        "id": i,
        "name": f"Item_{i}",
        "description": "This is a detailed description of the item that includes a lot of unnecessary text which bloats the prompt.",
        "metadata": {"created_at": "2023-01-01", "author": "admin", "tags": ["tag1", "tag2", "tag3"]}
    }
    for i in range(500)
]

def count_tokens(text: str, model: str = "gpt-4") -> int:
    """Counts the number of tokens in a text string using tiktoken."""
    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(text))

def build_prompt(query: str) -> str:
    """Builds a naive prompt including all context verbatim."""
    prompt = f"System: You are a helpful assistant.\n\n"
    
    prompt += "--- DOCUMENT CONTEXT ---\n"
    prompt += LARGE_DOCUMENT + "\n\n"
    
    prompt += "--- CONVERSATION HISTORY ---\n"
    for turn in CONVERSATION_HISTORY:
        prompt += f"{turn['role'].capitalize()}: {turn['content']}\n"
    prompt += "\n"
    
    prompt += "--- TOOL OUTPUT ---\n"
    prompt += json.dumps(RAW_TOOL_OUTPUT, indent=2) + "\n\n"
    
    prompt += f"User Query: {query}\n"
    
    return prompt

if __name__ == "__main__":
    query = "Summarize the findings about Item_42."
    
    print("Building naive prompt...")
    prompt = build_prompt(query)
    
    token_count = count_tokens(prompt)
    
    print(f"\n--- NAIVE PIPELINE RESULTS ---")
    print(f"Total Input Tokens: {token_count:,}")
    print("This pipeline stuffs all context into the prompt, leading to high latency and cost.")
