import tiktoken
import json

# Simulating a large document with a few relevant sentences hidden inside
FILLER_1 = "This is generic filler text about quarterly goals and standard operational procedures without mentioning specific items. " * 2500
RELEVANT_1 = "During the recent assessment, we found that Item_42 showed a 34% increase in performance during Q3 testing. "
FILLER_2 = "More generic text about marketing initiatives and budget allocations for the upcoming fiscal year. " * 2500
RELEVANT_2 = "Furthermore, findings for Item_42 indicate the anomaly was caused by a caching issue in the main database cluster. "
LARGE_DOCUMENT = FILLER_1 + RELEVANT_1 + FILLER_2 + RELEVANT_2

CONVERSATION_HISTORY = [
    {"role": "user", "content": "Hello, can you help me?"},
    {"role": "assistant", "content": "Yes, I can help you with your tasks."},
] * 50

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
    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(text))

# --- OPTIMIZATION 1: RAG-style context trimming ---
def retrieve_relevant_chunks(document: str, query: str, top_k: int = 3) -> str:
    """Real keyword-based RAG: returns the top_k sentences that overlap most with the query."""
    import re
    # Split document into sentences (simple period split)
    sentences = [s.strip() for s in document.split('.') if s.strip()]
    if not sentences:
        return "No relevant context found in document."
        
    query_words = set(re.findall(r'\w+', query.lower()))
    
    scored_sentences = []
    for sentence in sentences:
        words = set(re.findall(r'\w+', sentence.lower()))
        score = len(query_words.intersection(words))
        scored_sentences.append((score, sentence))
        
    # Sort by score descending
    scored_sentences.sort(key=lambda x: x[0], reverse=True)
    
    top_sentences = [s for score, s in scored_sentences[:top_k] if score > 0]
    
    if not top_sentences:
        return "No relevant context found in document for the given query."
        
    return ". ".join(top_sentences) + "."

# --- OPTIMIZATION 2: Conversation Summarization ---
def summarize_history(history: list, keep_last_n: int = 4) -> str:
    """Compress older turns instead of repeating them verbatim."""
    if len(history) <= keep_last_n:
        return json.dumps(history)
    
    # Extractive summary of older turns (first user query + last assistant response before recent turns)
    if len(history) - keep_last_n >= 2:
        older_turns_summary = f"Original user request: '{history[0]['content']}'. Latest assistant checkpoint: '{history[-keep_last_n - 1]['content']}'"
    else:
        older_turns_summary = "User asked for help with tasks, and assistant agreed to help."
    recent_turns = history[-keep_last_n:]
    
    summarized_history = f"[System Summary of previous {len(history) - keep_last_n} turns]: {older_turns_summary}\n"
    for turn in recent_turns:
        summarized_history += f"{turn['role'].capitalize()}: {turn['content']}\n"
        
    return summarized_history

# --- OPTIMIZATION 3: Tool Output Filtering ---
def filter_tool_output(outputs: list, required_fields: list) -> list:
    """Trim verbose JSON outputs to only needed fields."""
    return [{k: v for k, v in item.items() if k in required_fields} for item in outputs]

def build_optimized_prompt(query: str) -> str:
    """Builds an optimized prompt using trimming, summarization, and filtering."""
    prompt = f"System: You are a helpful assistant.\n\n"
    
    prompt += "--- RELEVANT CONTEXT ---\n"
    prompt += retrieve_relevant_chunks(LARGE_DOCUMENT, query) + "\n\n"
    
    prompt += "--- CONVERSATION HISTORY ---\n"
    prompt += summarize_history(CONVERSATION_HISTORY) + "\n"
    
    prompt += "--- RELEVANT TOOL DATA ---\n"
    # For query "Summarize findings about Item_42", we only need id and name
    # We could also filter to only include items matching the query, but let's just trim fields for now.
    filtered_output = filter_tool_output(RAW_TOOL_OUTPUT, ["id", "name"])
    import re
    query_words = set(re.findall(r'\w+', query))
    relevant_items = [
        item for item in filtered_output 
        if str(item['id']) in query_words or item['name'] in query_words
    ]
    if not relevant_items:
        relevant_items = filtered_output[:5] # just a fallback
        
    prompt += json.dumps(relevant_items, indent=2) + "\n\n"
    
    prompt += f"User Query: {query}\n"
    
    return prompt

if __name__ == "__main__":
    query = "Summarize the findings about Item_42."
    
    # Run Before Pipeline logic just to get the count for comparison
    from before_pipeline import build_prompt as build_naive_prompt
    naive_prompt = build_naive_prompt(query)
    naive_tokens = count_tokens(naive_prompt)
    
    print("Building optimized prompt...")
    optimized_prompt = build_optimized_prompt(query)
    optimized_tokens = count_tokens(optimized_prompt)
    
    print(f"\n--- TOKEN OPTIMIZATION RESULTS ---")
    print(f"Before (Naive): {naive_tokens:,} tokens")
    print(f"After (Optimized): {optimized_tokens:,} tokens")
    
    reduction = (naive_tokens - optimized_tokens) / naive_tokens * 100
    print(f"Reduction: {reduction:.2f}%\n")
    
    print("Comparison JSON:")
    comparison = {
        "naive_tokens": naive_tokens,
        "optimized_tokens": optimized_tokens,
        "savings_percentage": round(reduction, 2)
    }
    print(json.dumps(comparison, indent=2))

    print("\n--- OPTIMIZED PROMPT OUTPUT ---")
    print(optimized_prompt)

