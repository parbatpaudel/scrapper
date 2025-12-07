# RAG System with SuperMemory Integration

## Overview

The AI Web Scraper now uses **RAG (Retrieval Augmented Generation)** to efficiently handle large scraped content without hitting token limits.

## How It Works

### Before (Old System) ❌
- Sent **entire scraped content** (up to 30k chars) with every chat message
- Hit token limits on large websites
- Wasted API tokens
- Couldn't handle long conversations

### After (RAG System) ✅
- **Chunks content** into 1000-character pieces
- **Stores chunks** in SuperMemory (vector database)
- **Retrieves only relevant chunks** (top 5) based on your question
- **Saves tokens** by sending only what's needed
- **Handles unlimited content** size

## Architecture

```
Scraped Content (any size)
    ↓
Chunking (1000 chars each)
    ↓
SuperMemory Storage
    ↓
User Question → Search → Top 5 Relevant Chunks
    ↓
Send to Groq AI (only ~5000 chars instead of 30k+)
    ↓
Response
```

## SuperMemory Integration

### Cloud Mode (Recommended)
- Uses SuperMemory API for vector search
- Better relevance matching
- Requires `SUPERMEMORY_API_KEY` in secrets

### Local Fallback
- Keyword-based search if API unavailable
- Still works without SuperMemory API
- Automatic fallback on errors

## Token Savings

### Example: Large Website (100k chars)

**Old System:**
- Every message: 30k chars context + message + history
- 10 messages = ~300k tokens used
- Cost: ~$0.30 (at $1/1M tokens)

**RAG System:**
- Every message: ~5k chars (5 chunks) + message + history
- 10 messages = ~50k tokens used
- Cost: ~$0.05 (at $1/1M tokens)
- **Savings: 83%** 💰

## Features

### Smart Chunking
- Splits content at word boundaries
- 1000 chars per chunk (configurable)
- Preserves context within chunks

### Relevance Scoring
- Keyword overlap detection
- Frequency-based ranking
- Returns top 5 most relevant chunks

### Conversation History
- Keeps last 6 messages (reduced from 10)
- Further token savings
- Maintains conversation context

### Statistics Dashboard
Shows in UI:
- **Content Chunks**: Number of stored chunks
- **Total Chars**: Total content size
- **RAG Mode**: Active/Inactive status
- **SuperMemory**: API/Local mode

## Configuration

### Environment Variables

```bash
# Required for AI
GROQ_API_KEY="your_groq_key"
GROQ_MODEL="mixtral-8x7b-32768"

# Optional for enhanced RAG
SUPERMEMORY_API_KEY="your_supermemory_key"
```

### Streamlit Secrets (Cloud)

```toml
GROQ_API_KEY = "your_groq_key"
GROQ_MODEL = "mixtral-8x7b-32768"
SUPERMEMORY_API_KEY = "your_supermemory_key"
```

## Usage

### Automatic
RAG is **enabled by default** when you scrape content. No configuration needed!

### Manual Control
```python
# Initialize with RAG (default)
ai = AIChat(content, use_rag=True)

# Disable RAG (old behavior)
ai = AIChat(content, use_rag=False)

# Get statistics
stats = ai.get_stats()
print(f"Chunks: {stats['total_chunks']}")
print(f"RAG Active: {stats['using_rag']}")
```

## Benefits

✅ **Handle Large Websites**: No more 30k char limit
✅ **Save Tokens**: 80%+ reduction in API usage
✅ **Better Performance**: Faster responses with less data
✅ **Longer Conversations**: More history without hitting limits
✅ **Cost Effective**: Significantly lower API costs
✅ **Automatic Fallback**: Works without SuperMemory API

## Technical Details

### Chunking Algorithm
```python
def _chunk_content(content: str, chunk_size: int = 1000) -> List[str]:
    """Split at word boundaries, ~1000 chars per chunk"""
    words = content.split()
    chunks = []
    current_chunk = []
    current_size = 0
    
    for word in words:
        current_chunk.append(word)
        current_size += len(word) + 1
        
        if current_size >= chunk_size:
            chunks.append(' '.join(current_chunk))
            current_chunk = []
            current_size = 0
    
    return chunks
```

### Search Algorithm
```python
def search(query: str, top_k: int = 5) -> List[str]:
    """Score chunks by keyword overlap and frequency"""
    query_words = set(query.lower().split())
    
    scored_chunks = []
    for chunk in chunks:
        chunk_words = set(chunk.lower().split())
        overlap = len(query_words & chunk_words)
        frequency = sum(chunk.lower().count(word) for word in query_words)
        score = overlap + frequency
        scored_chunks.append((score, chunk))
    
    # Return top 5
    scored_chunks.sort(reverse=True)
    return [chunk for score, chunk in scored_chunks[:top_k]]
```

## Future Enhancements

🔮 **Planned Features:**
- Vector embeddings for semantic search
- Adjustable chunk size
- Custom retrieval strategies
- Caching for repeated queries
- Multi-language support

## Troubleshooting

### "Not enough context in response"
- Increase `top_k` from 5 to 10 chunks
- Reduce chunk size for more granular retrieval

### "SuperMemory API errors"
- System automatically falls back to local search
- Check API key in secrets
- Verify API endpoint availability

### "Still hitting token limits"
- Reduce history from 6 to 4 messages
- Decrease `max_tokens` in response
- Use smaller model (e.g., llama-3.1-8b)

## Credits

Built with:
- **Groq**: Fast LLM inference
- **SuperMemory**: Vector storage and retrieval
- **Streamlit**: Beautiful UI framework

---

**Version**: 2.0 with RAG
**Last Updated**: December 2024
