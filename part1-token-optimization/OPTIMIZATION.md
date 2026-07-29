# Token and Cost Optimization

This document details the strategies implemented in the "after" pipeline to dramatically reduce token usage, improving cost and latency.

## Context

In an LLM agent workflow, it's common to accidentally create a bloated context window by injecting large documents verbatim, the full unfiltered conversation history, and raw JSON outputs from tools or databases. This often pushes queries to 100K+ tokens, slowing down response times and exploding API costs.

## Implemented Optimizations

### 1. Retrieval-Augmented Generation (RAG) Context Trimming
**Before:** The entire `LARGE_DOCUMENT` is stuffed into the prompt.
**After:** We use keyword-based retrieval to split the document into sentences, score them based on overlap with the user's query, and return the top `k` sentences.
- **Tradeoff:** Keyword overlap retrieval is simpler and cheaper than true embedding-based vector search, but less semantically accurate. It may miss relevant content that uses different wording than the query (a known limitation of lexical vs semantic search).

### 2. Conversation Summarization
**Before:** Every turn of the conversation history is appended verbatim to the prompt.
**After:** We keep only the last `N` turns (e.g., 4) verbatim to maintain immediate conversational context. All older turns are condensed using an extractive summary (combining the original user request and the most recent assistant checkpoint). Note: In a production environment, this is where a real LLM summarization call (using a fast/cheap model) would normally be inserted.
- **Tradeoff:** Summarization loses fine-grained details from early turns. Keeping the last `N` turns verbatim mitigates this issue while drastically reducing the prompt size.

### 3. Tool Output Filtering
**Before:** Raw JSON dumps from mocked database queries are placed in the prompt (e.g., including large description text, metadata tags, etc., for hundreds of items).
**After:** We filter the JSON objects to only include the keys strictly necessary to answer the query (e.g., `id` and `name`). We also filter the list down to only the relevant items.
- **Tradeoff:** If the LLM suddenly needs a field that was filtered out, it won't be able to answer the question. The filter mapping needs to be carefully aligned with the agent's task.

## Savings Achieved

By applying these three optimizations, the input tokens for a standard query decreased drastically:

```json
{
  "naive_tokens": 129134,
  "optimized_tokens": 201,
  "savings_percentage": 99.84
}
```
*(Numbers approximate based on `tiktoken` execution on the simulated data).*

These optimizations transformed a ~129K token prompt into a highly focused ~200 token prompt, resulting in a >99% reduction in cost and significantly lower latency.

### ⚠️ Note on the 99.84% Reduction Figure
It is important to clarify *why* this specific savings percentage is so exceptionally high. The mock `LARGE_DOCUMENT` used in this test is deliberately constructed as an extreme simulation: it consists of ~99% repeated filler text and only 2 highly relevant sentences. Because the keyword retrieval correctly identifies and drops the 5000+ irrelevant filler sentences entirely, the prompt is compressed almost completely.

In a real-world document (which would have much less redundancy and more varied, nuanced content touching on the query's topic), typical token savings from this retrieval technique would more realistically fall in the **60% to 90% range**. The 99.84% figure achieved here reflects this specific test case's extreme redundancy, rather than a general guarantee of the technique's real-world performance.
