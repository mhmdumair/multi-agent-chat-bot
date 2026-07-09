import time

import os
from dotenv import load_dotenv

load_dotenv()

class SessionManager:
    def __init__(self):
        self.sessions = {}
        # Fetch from env, default to 30 mins
        timeout_minutes = int(os.environ.get("SESSION_TIMEOUT_MINUTES", 30))
        self.timeout_seconds = timeout_minutes * 60
        # Fetch from env, default to 6 (3 interactions)
        self.chat_history_size = int(os.environ.get("CHAT_HISTORY_SIZE", 6))

    def get_session(self, session_id="local_user"):
        """
        Retrieves the active session for the given ID. 
        If it doesn't exist or has timed out, returns a new blank session.
        """
        current_time = time.time()
        
        if session_id in self.sessions:
            session = self.sessions[session_id]
            # Check for timeout
            if current_time - session['last_active'] > self.timeout_seconds:
                # Session expired, clear it
                self.clear_session(session_id)
            else:
                # Session valid, return it
                return session
                
        # Create a new session
        new_session = {
            'is_authenticated': False,
            'phone': None,
            'nic': None,
            'last_active': current_time,
            'awaiting_auth': False,
            'pending_query': None,
            'chat_history': [],
            'cached_profile': None
        }
        self.sessions[session_id] = new_session
        return new_session

    def update_activity(self, session_id="local_user"):
        """Updates the last_active timestamp for the session."""
        if session_id in self.sessions:
            self.sessions[session_id]['last_active'] = time.time()

    def clear_session(self, session_id="local_user"):
        """Wipes the session data to force a restart/re-authentication."""
        if session_id in self.sessions:
            del self.sessions[session_id]
            
    def set_cached_profile(self, session_id, profile_data):
        """Caches the profile data string for the duration of the session."""
        if session_id in self.sessions:
            self.sessions[session_id]['cached_profile'] = profile_data
            
    def set_authenticated(self, session_id, phone, nic):
        """Marks the session as authenticated and stores verified identity."""
        if session_id in self.sessions:
            self.sessions[session_id]['is_authenticated'] = True
            self.sessions[session_id]['phone'] = phone
            self.sessions[session_id]['nic'] = nic
            self.sessions[session_id]['awaiting_auth'] = False
            self.update_activity(session_id)
            
    def set_awaiting_auth(self, session_id="local_user", pending_query=None):
        """Flags the session as currently waiting for auth credentials and stores original query."""
        if session_id in self.sessions:
            self.sessions[session_id]['awaiting_auth'] = True
            self.sessions[session_id]['pending_query'] = pending_query
            self.update_activity(session_id)
            
    def add_to_history(self, session_id, role, content):
        """Adds a message to the chat history and limits it based on config."""
        if session_id in self.sessions:
            history = self.sessions[session_id]['chat_history']
            history.append({"role": role, "content": content})
            if len(history) > self.chat_history_size:
                history.pop(0)
            self.update_activity(session_id)
            
    def get_history_string(self, session_id):
        """Formats the chat history into a string for Gemini."""
        if session_id not in self.sessions:
            return "No previous conversation."
            
        history = self.sessions[session_id]['chat_history']
        if not history:
            return "No previous conversation."
            
        history_str = "--- PREVIOUS CONVERSATION CONTEXT ---\n"
        for msg in history:
            role = "User" if msg['role'] == "user" else "AI"
            history_str += f"{role}: {msg['content']}\n"
        history_str += "-------------------------------------\n"
        return history_str

# Singleton instance for the app to share
session_store = SessionManager()
