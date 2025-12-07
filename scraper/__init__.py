"""
Scraper module
"""

from .web_scraper import (
    SmartWebScraper,
    QuickScraper,
    ScrapedPage,
)

from .ai_parser import (
    AIParser,
    AIChat,
    GroqProvider,
    LocalRAG,
    is_groq_configured,
)

from .exporter import (
    DataExporter,
    export_to_json,
    export_to_csv,
)

from .chat_manager import (
    ChatSessionManager,
    ChatSession,
)

__all__ = [
    "SmartWebScraper",
    "QuickScraper",
    "ScrapedPage",
    "AIParser",
    "AIChat",
    "GroqProvider",
    "LocalRAG",
    "is_groq_configured",
    "DataExporter",
    "export_to_json",
    "export_to_csv",
    "ChatSessionManager",
    "ChatSession",
]
