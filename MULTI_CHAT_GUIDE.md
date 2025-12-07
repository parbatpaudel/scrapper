# Multi-Chat Session System

## Overview

The WebScraper AI Pro now features a comprehensive multi-chat session management system that allows you to create and manage multiple independent chat sessions. Each session maintains its own conversation history, scraped content, and AI context.

## Key Features

### 1. **Independent Chat Sessions**
- Create unlimited chat sessions
- Each session has its own isolated AI context
- Conversations in one session don't affect others
- Perfect for organizing different scraping projects

### 2. **Persistent Storage**
- All chat sessions are automatically saved to disk
- Sessions persist across browser refreshes and app restarts
- Data is stored in JSON format in the `chat_sessions/` directory
- No data loss - your conversations are always safe

### 3. **Session Management**
- **Create**: Click "➕ New Chat Session" in the sidebar
- **Switch**: Click on any session to make it active
- **Delete**: Use the 🗑️ button to remove unwanted sessions
- **Rename**: Sessions are automatically named with timestamp

### 4. **Visual Indicators**
- 🟢 Green dot shows the currently active session
- ⚪ White dot shows inactive sessions
- Active session banner at the top of the page
- Real-time message and URL counts for each session

### 5. **Isolated AI Context**
- Each session maintains its own AI assistant instance
- AI only has access to content scraped in that specific session
- Chat history is session-specific
- Clear chat history without affecting other sessions

## How to Use

### Creating a New Session

1. Click the **"➕ New Chat Session"** button in the sidebar
2. A new session will be created with a timestamp name
3. The new session becomes active automatically

### Switching Between Sessions

1. Click on any session name in the sidebar
2. The session becomes active (indicated by 🟢)
3. All content and chat history for that session loads
4. The AI context switches to that session's scraped data

### Scraping Content in a Session

1. Make sure the desired session is active
2. Enter URL(s) and select extraction mode
3. Click "🚀 Start Extraction Process"
4. Content is saved to the active session only
5. AI assistant is initialized with the scraped content

### Chatting with AI

1. Ensure you have scraped content in the active session
2. Navigate to the "🤖 AI Assistant" tab
3. Type your question in the input field
4. Click "Send" to get AI responses
5. All messages are saved to the active session

### Managing Sessions

- **View Session Info**: Each session shows message count and URL count
- **Delete Session**: Click the 🗑️ button next to any session
- **Clear Chat**: Use "🧹 Clear Chat History" to reset messages (keeps scraped data)
- **Total Sessions**: View count at the bottom of the sidebar

## Data Storage

### Storage Location
```
custom web scraper/
└── chat_sessions/
    ├── <session-id-1>.json
    ├── <session-id-2>.json
    └── <session-id-3>.json
```

### Session Data Structure
Each session file contains:
```json
{
  "session_id": "unique-uuid",
  "name": "Chat 12/06 21:48",
  "created_at": "2025-12-06T21:48:00",
  "updated_at": "2025-12-06T22:15:00",
  "messages": [
    {
      "role": "user",
      "content": "What is this page about?",
      "timestamp": "2025-12-06T21:50:00"
    },
    {
      "role": "assistant",
      "content": "This page discusses...",
      "timestamp": "2025-12-06T21:50:05"
    }
  ],
  "scraped_content": "Full text content...",
  "scraped_urls": ["https://example.com"],
  "pages_data": {
    "https://example.com": {
      "url": "https://example.com",
      "title": "Example Page",
      "content": "Page content...",
      "word_count": 1500,
      "content_type": "page",
      "links_found": 25,
      "scraped_at": "2025-12-06T21:48:30",
      "value_score": 1.0
    }
  }
}
```

## Use Cases

### 1. **Multiple Projects**
- Create separate sessions for different clients or projects
- Keep research organized by topic
- Compare information from different sources

### 2. **Iterative Research**
- Start a new session for each research iteration
- Keep historical data in old sessions
- Build on previous findings without mixing contexts

### 3. **A/B Testing**
- Scrape different versions of a website in separate sessions
- Compare AI analysis side-by-side
- Maintain independent contexts for accurate comparison

### 4. **Team Collaboration**
- Different team members can work in different sessions
- Share session files for collaboration
- Maintain separate contexts for different tasks

## Technical Details

### Session Manager (`ChatSessionManager`)
- Handles all session CRUD operations
- Manages persistent storage
- Tracks active session
- Auto-saves on every update

### Chat Session (`ChatSession`)
- Encapsulates session data
- Provides methods for message management
- Handles serialization/deserialization
- Tracks timestamps for sorting

### AI Instance Management
- One AI instance per session
- Instances stored in `st.session_state.ai_instances`
- Automatically initialized when content is scraped
- Cleared when session is deleted

## Best Practices

1. **Organize Sessions**: Give sessions meaningful names (feature coming soon)
2. **Regular Cleanup**: Delete old sessions you no longer need
3. **Backup Important Data**: Export critical data before deleting sessions
4. **Session Limits**: While unlimited, keep active sessions manageable
5. **Clear Chat**: Use clear chat to reset conversation without losing scraped data

## Troubleshooting

### Session Not Loading
- Check if `chat_sessions/` directory exists
- Verify JSON files are not corrupted
- Restart the application

### AI Not Responding
- Ensure GROQ_API_KEY is configured
- Verify content has been scraped in the active session
- Check if AI instance exists for the session

### Messages Not Saving
- Confirm session is active (green dot)
- Check write permissions for `chat_sessions/` directory
- Look for error messages in console

### Session Deleted Accidentally
- Check `chat_sessions/` directory for backup
- Session files are only deleted when you click 🗑️
- No automatic deletion occurs

## Future Enhancements

Potential improvements for the multi-chat system:

- [ ] Session renaming UI
- [ ] Session search and filtering
- [ ] Export/import session files
- [ ] Session templates
- [ ] Shared sessions (multi-user)
- [ ] Session tags and categories
- [ ] Session merge functionality
- [ ] Advanced session analytics
- [ ] Session archiving
- [ ] Bulk session operations

## API Reference

### ChatSessionManager

```python
# Create manager
manager = ChatSessionManager(storage_dir="chat_sessions")

# Create session
session = manager.create_session(name="My Project")

# Get session
session = manager.get_session(session_id)

# Get active session
active = manager.get_active_session()

# Set active session
manager.set_active_session(session_id)

# Delete session
manager.delete_session(session_id)

# Update session
manager.update_session(session)

# Get all sessions
sessions = manager.get_all_sessions()

# Rename session
manager.rename_session(session_id, "New Name")

# Clear messages
manager.clear_session_messages(session_id)
```

### ChatSession

```python
# Create session
session = ChatSession(session_id="uuid", name="My Chat")

# Add message
session.add_message(role="user", content="Hello")

# Set scraped data
session.set_scraped_data(content, urls, pages)

# Clear messages
session.clear_messages()

# Serialize
data = session.to_dict()

# Deserialize
session = ChatSession.from_dict(data)
```

## Support

For issues or questions about the multi-chat session system:
1. Check this documentation
2. Review the troubleshooting section
3. Examine session JSON files for corruption
4. Check application logs for errors

---

**Version**: 2.0  
**Last Updated**: December 6, 2025  
**Feature**: Multi-Chat Session Management
