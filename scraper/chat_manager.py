"""
Multi-Chat Session Manager with Persistent Storage
Manages multiple independent chat sessions with their own contexts and histories
"""

import os
import json
import uuid
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path


class ChatSession:
    """Represents a single chat session with its own context and history"""
    
    def __init__(self, session_id: str = None, name: str = None):
        self.session_id = session_id or str(uuid.uuid4())
        self.name = name or f"Chat {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        self.created_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()
        self.messages: List[Dict] = []
        self.scraped_content: str = ""
        self.scraped_urls: List[str] = []
        self.pages_data: Dict = {}
        
    def add_message(self, role: str, content: str):
        """Add a message to the chat history"""
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        self.updated_at = datetime.now().isoformat()
    
    def set_scraped_data(self, content: str, urls: List[str], pages: Dict):
        """Set the scraped content for this session"""
        self.scraped_content = content
        self.scraped_urls = urls
        self.pages_data = pages
        self.updated_at = datetime.now().isoformat()
    
    def clear_messages(self):
        """Clear all messages in this session"""
        self.messages = []
        self.updated_at = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert session to dictionary for JSON serialization"""
        return {
            "session_id": self.session_id,
            "name": self.name,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "messages": self.messages,
            "scraped_content": self.scraped_content,
            "scraped_urls": self.scraped_urls,
            "pages_data": self.pages_data
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ChatSession':
        """Create session from dictionary"""
        session = cls(session_id=data["session_id"], name=data["name"])
        session.created_at = data.get("created_at", session.created_at)
        session.updated_at = data.get("updated_at", session.updated_at)
        session.messages = data.get("messages", [])
        session.scraped_content = data.get("scraped_content", "")
        session.scraped_urls = data.get("scraped_urls", [])
        session.pages_data = data.get("pages_data", {})
        return session


class ChatSessionManager:
    """Manages multiple chat sessions with persistent storage"""
    
    def __init__(self, storage_dir: str = "chat_sessions"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        self.sessions: Dict[str, ChatSession] = {}
        self.active_session_id: Optional[str] = None
        self._load_all_sessions()
    
    def _get_session_file(self, session_id: str) -> Path:
        """Get the file path for a session"""
        return self.storage_dir / f"{session_id}.json"
    
    def _save_session(self, session: ChatSession):
        """Save a single session to disk"""
        file_path = self._get_session_file(session.session_id)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(session.to_dict(), f, indent=2, ensure_ascii=False)
    
    def _load_session(self, session_id: str) -> Optional[ChatSession]:
        """Load a single session from disk"""
        file_path = self._get_session_file(session_id)
        if not file_path.exists():
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return ChatSession.from_dict(data)
        except Exception as e:
            print(f"Error loading session {session_id}: {e}")
            return None
    
    def _load_all_sessions(self):
        """Load all sessions from disk"""
        if not self.storage_dir.exists():
            return
        
        for file_path in self.storage_dir.glob("*.json"):
            session_id = file_path.stem
            session = self._load_session(session_id)
            if session:
                self.sessions[session_id] = session
    
    def create_session(self, name: str = None) -> ChatSession:
        """Create a new chat session"""
        session = ChatSession(name=name)
        self.sessions[session.session_id] = session
        self.active_session_id = session.session_id
        self._save_session(session)
        return session
    
    def get_session(self, session_id: str) -> Optional[ChatSession]:
        """Get a session by ID"""
        return self.sessions.get(session_id)
    
    def get_active_session(self) -> Optional[ChatSession]:
        """Get the currently active session"""
        if self.active_session_id:
            return self.sessions.get(self.active_session_id)
        return None
    
    def set_active_session(self, session_id: str):
        """Set the active session"""
        if session_id in self.sessions:
            self.active_session_id = session_id
    
    def delete_session(self, session_id: str):
        """Delete a session"""
        if session_id in self.sessions:
            # Delete file
            file_path = self._get_session_file(session_id)
            if file_path.exists():
                file_path.unlink()
            
            # Remove from memory
            del self.sessions[session_id]
            
            # Update active session if needed
            if self.active_session_id == session_id:
                if self.sessions:
                    self.active_session_id = list(self.sessions.keys())[0]
                else:
                    self.active_session_id = None
    
    def update_session(self, session: ChatSession):
        """Update and save a session"""
        self.sessions[session.session_id] = session
        self._save_session(session)
    
    def get_all_sessions(self) -> List[ChatSession]:
        """Get all sessions sorted by update time (most recent first)"""
        return sorted(
            self.sessions.values(),
            key=lambda s: s.updated_at,
            reverse=True
        )
    
    def rename_session(self, session_id: str, new_name: str):
        """Rename a session"""
        session = self.get_session(session_id)
        if session:
            session.name = new_name
            session.updated_at = datetime.now().isoformat()
            self._save_session(session)
    
    def clear_session_messages(self, session_id: str):
        """Clear messages in a session"""
        session = self.get_session(session_id)
        if session:
            session.clear_messages()
            self._save_session(session)
