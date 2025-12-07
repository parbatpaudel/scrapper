"""
AI Parser with Chat - Fixed Model
"""

import os
from typing import List, Dict
from dotenv import load_dotenv

# Load env for local development
try:
    from dotenv import load_dotenv
    # 1. Try .env
    env_path = os.path.join(os.getcwd(), '.env')
    if os.path.exists(env_path):
        load_dotenv(env_path, override=True)
    
    # 2. Key check - if missing, try .env.example (User habit fallback)
    if not os.getenv("GROQ_API_KEY") and os.path.exists(os.path.join(os.getcwd(), '.env.example')):
        print("⚠️ Loading keys from .env.example as fallback")
        load_dotenv(os.path.join(os.getcwd(), '.env.example'), override=True)
        
except ImportError:
    pass

# Config - Check Streamlit secrets first, then environment variables
def get_config(key: str, default: str = "") -> str:
    """Get config from st.secrets (Streamlit Cloud) or environment variables (local)"""
    val = os.getenv(key)
    if val:
        return val
        
    try:
        import streamlit as st
        # Try Streamlit secrets first (for cloud deployment)
        if hasattr(st, 'secrets') and key in st.secrets:
            return st.secrets[key]
    except:
        pass
    
    return default

GROQ_API_KEY = get_config("GROQ_API_KEY")
# Using the model specified by user or env
GROQ_MODEL = get_config("GROQ_MODEL", "mixtral-8x7b-32768")


class GroqProvider:
    def __init__(self):
        self.api_key = GROQ_API_KEY
        self.model = GROQ_MODEL
        self.client = None
    
    def _init(self):
        if not self.client:
            from groq import Groq
            self.client = Groq(api_key=self.api_key)
    
    def chat(self, messages: List[Dict], max_tokens: int = 4000) -> str:
        self._init()
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.3,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content
    
    def is_available(self) -> bool:
        return bool(self.api_key)


class SemanticRAG:
    """
    Advanced RAG system using Qdrant (Vector DB) and FastEmbed (Local Embeddings).
    Provides semantic search capabilities ("meaning" over "keywords").
    """
    def __init__(self):
        self.available = False
        self.collection_name = "website_content"
        self.client = None
        self.model = None
        self.init_error = None
        
        try:
            from qdrant_client import QdrantClient
            from qdrant_client.http import models
            import fastembed
            from fastembed import TextEmbedding
            
            # Initialize local in-memory vector DB
            self.client = QdrantClient(":memory:")
            # Use smaller model if possible, or cache
            self.model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
            
            # Create collection
            self.client.recreate_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=384,  # Dimension for BAAI/bge-small-en-v1.5
                    distance=models.Distance.COSINE
                )
            )
            self.available = True
            
        except ImportError as e:
            self.init_error = f"Missing dependencies: {e}"
            print(f"Semantic RAG Error: {e}")
        except Exception as e:
            self.init_error = f"Init execution error: {e}"
            print(f"Semantic RAG Error: {e}")

    def add(self, content: str, metadata: dict = None):
        """Add content to the Vector RAG system"""
        if not self.available:
            return
            
        try:
            from qdrant_client.http import models
            
            # Chunking (cleaner chunks for embedding)
            # 500 chars overlap to maintain context
            chunk_size = 500
            words = content.split()
            chunks = []
            
            # Create sliding window chunks - SMALLER GRANULARITY
            # 100 words = approx 130 tokens (Sentence/Paragraph level)
            chunk_step = 50
            chunk_window = 100
            
            for i in range(0, len(words), chunk_step): 
                chunk = " ".join(words[i:i + chunk_window])
                if len(chunk) > 30: # Ignore tiny chunks
                    chunks.append(chunk)
            
            if not chunks:
                return

            # Embed chunks
            embeddings = list(self.model.embed(chunks))
            
            # Add to Qdrant
            points = []
            for i, (chunk, vector) in enumerate(zip(chunks, embeddings)):
                points.append(models.PointStruct(
                    id=i,
                    vector=vector.tolist(),
                    payload={"text": chunk, "source": "web"}
                ))
            
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            
        except Exception as e:
            print(f"Error adding to Semantic RAG: {e}")

    def search(self, query: str, top_k: int = 5) -> List[str]:
        """Semantic search using vector similarity"""
        if not self.available:
            return []
            
        try:
            # Use query_points instead of search (for compatibility)
            search_result = self.client.query_points(
                collection_name=self.collection_name,
                query=list(self.model.embed([query]))[0].tolist(),
                limit=top_k,
                with_payload=True,
                with_vectors=False
            )
            
            results = []
            # Access points from QueryResponse
            for hit in search_result.points:
                # Filter low relevance matches (Cosine similarity threshold)
                # 0.4 is a reasonable threshold for "somewhat relevant" in BGE
                if hit.score > 0.35: 
                    results.append(hit.payload["text"])
                    
            return results
            
        except Exception as e:
            print(f"Error searching Semantic RAG: {e}")
            return []
            
    def clear(self):
        if self.available:
             # Logic to clear or reset would go here, for :memory: client we just re-init or recreate
             try:
                 from qdrant_client.http import models
                 self.client.recreate_collection(
                    collection_name=self.collection_name,
                    vectors_config=models.VectorParams(
                        size=384,
                        distance=models.Distance.COSINE
                    )
                )
             except:
                 pass


class LocalRAG:
    """
    Fallback: Local Retrieval-Augmented Generation system using keyword overlap/TF-IDF scoring.
    Used when Semantic RAG dependencies are missing.
    """
    def __init__(self):
        self.chunks = []
        self.chunk_size = 1000
        self.overlap = 100
    
    def _create_chunks(self, text: str) -> List[str]:
        """Split text into overlapping chunks"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), self.chunk_size - self.overlap):
            chunk = " ".join(words[i:i + self.chunk_size])
            if chunk:
                chunks.append(chunk)
                
        return chunks
    
    def add(self, content: str, metadata: dict = None):
        """Add content to the RAG system"""
        new_chunks = self._create_chunks(content)
        self.chunks.extend(new_chunks)
    
    def search(self, query: str, top_k: int = 5) -> List[str]:
        """
        Search for relevant chunks using keyword density and relevance scoring.
        Implements a simplified BM25-like algorithm.
        """
        if not self.chunks:
            return []
            
        query_words = set(query.lower().split())
        if not query_words:
            return self.chunks[:top_k]
            
        scored_chunks = []
        
        for chunk in self.chunks:
            chunk_lower = chunk.lower()
            chunk_words = chunk_lower.split()
            chunk_len = len(chunk_words)
            
            # thorough scoring
            score = 0
            found_words = 0
            
            for q_word in query_words:
                count = chunk_lower.count(q_word)
                if count > 0:
                    found_words += 1
                    # Weight matches higher
                    score += count * 2
                    
            # Bonus for having multiple distinct query words (coverage)
            score += found_words * 5
            
            # Penalize very short chunks that might just be headers
            if chunk_len < 20:
                score *= 0.5
                
            scored_chunks.append((score, chunk))
        
        # Sort by score descending
        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        
        # Return top K chunks, even if score is 0 (as fallback)
        return [chunk for score, chunk in scored_chunks[:top_k]]
    
    def clear(self):
        self.chunks = []


class AIChat:
    def __init__(self, content: str = "", use_rag: bool = True):
        self.provider = GroqProvider()
        
        # Initialize Semantic RAG first, fall back to LocalRAG if dependencies missing
        self.rag = SemanticRAG()
        if not self.rag.available:
            self.rag = LocalRAG()
            self.rag_type = "Keyword (Basic)"
        else:
            self.rag_type = "Semantic (Vector)"
            
        self.content = content
        self.history: List[Dict] = []
        self.use_rag = use_rag
        
        if content:
            self.rag.add(content)
    
    def set_context(self, content: str):
        self.content = content
        self.rag.add(content)
    
    def chat(self, message: str, bypass_llm: bool = False) -> str:
        if not self.provider.is_available() and not bypass_llm:
            return "⚠️ Error: Missing GROQ_API_KEY. Please add it to your .env file, or check 'Bypass LLM' to see extracted data without AI."
        
        # RAG: Retrieve only relevant chunks instead of sending all content
        if self.use_rag:
            relevant_chunks = self.rag.search(message, top_k=4)
            if relevant_chunks:
                # If bypassing LLM, return the chunks directly
                if bypass_llm:
                    formatted_result = f"**🔍 Direct Extraction ({len(relevant_chunks)} Relevance Matches):**\n\n"
                    for i, chunk in enumerate(relevant_chunks, 1):
                        formatted_result += f"**Result {i}:**\n> {chunk.strip()}\n\n---\n\n"
                    
                    self.history.append({"role": "user", "content": message})
                    self.history.append({"role": "assistant", "content": formatted_result})
                    return formatted_result

                context = "\n\n...\n\n".join(relevant_chunks)
                # Estimate tokens (approx 4 chars per token)
                context_tokens = len(context) // 4
                total_tokens = len(self.content) // 4
                savings = total_tokens - context_tokens
                saving_percent = round((savings / total_tokens) * 100) if total_tokens > 0 else 0
                
                metrics = f"Retrieved {len(relevant_chunks)} relevant sections ({context_tokens} tokens). Saved ~{savings} tokens ({saving_percent}%)"
            else:
                # Fallback if no relevant keywords found (unlikely) or empty
                if bypass_llm:
                    return "No relevant information found in the content for your query."
                    
                context = self.content[:20000]
                metrics = "Using start of content (no RAG matches)"
        else:
            if bypass_llm:
                return "RAG is disabled. Enable RAG to use direct extraction."
                
            context = self.content[:30000]
            metrics = "RAG disabled, using full content (truncated)"
        
        system = f"""You are a helpful assistant with access to scraped website data.
Answer questions based ONLY on the provided context.

CONTEXT ({metrics}):
{context}

Instructions:
- Answer based ONLY on the context above
- If information is not in the context, say "I don't have that information in the scraped content"
- Be conversational and concise
- Cite specific details from the context"""

        messages = [{"role": "system", "content": system}]
        
        # Include context-aware history
        # We limit history to keep tokens low, assuming new RAG context is most important
        messages.extend(self.history[-4:]) 
        messages.append({"role": "user", "content": message})
        
        try:
            response = self.provider.chat(messages, max_tokens=1500)
            self.history.append({"role": "user", "content": message})
            self.history.append({"role": "assistant", "content": response})
            return response
        except Exception as e:
            return f"Error: {str(e)}"
    
    def clear(self):
        self.history = []
    
    def get_stats(self) -> dict:
        """Get statistics about stored content"""
        # Count chunks based on RAG type
        if hasattr(self.rag, 'client'): # SemanticRAG
             # Qdrant client doesn't give simple count easily without query, so we'll approximate or skip
             # Using hardcoded or tracked count would be better, but for now we safeguard
             chunk_count = "N/A (Vector DB)" 
             total_chars_count = len(self.content) 
        else:
             chunk_count = len(self.rag.chunks)
             total_chars_count = sum(len(c) for c in self.rag.chunks)

        return {
            "total_chunks": chunk_count,
            "total_chars": total_chars_count,
            "history_length": len(self.history),
            "using_rag": self.use_rag,
            "rag_type": getattr(self, "rag_type", "Unknown")
        }


class AIParser:
    def __init__(self):
        self.provider = GroqProvider()
    
    def extract(self, content: str, request: str) -> str:
        prompt = f"Extract from this content:\n\nREQUEST: {request}\n\nCONTENT:\n{content[:25000]}"
        return self.provider.chat([{"role": "user", "content": prompt}])
    
    def summarize(self, content: str) -> str:
        prompt = f"Summarize this content:\n\n{content[:25000]}"
        return self.provider.chat([{"role": "user", "content": prompt}])
    
    def analyze_brand(self, content: str) -> str:
        prompt = f"Analyze this brand:\n\n{content[:25000]}\n\nInclude: Overview, Products, Audience, Values, Contact"
        return self.provider.chat([{"role": "user", "content": prompt}])


def is_groq_configured() -> bool:
    return bool(GROQ_API_KEY)

