import time

class SessionManager:
    def __init__(self, timeout_minutes=5):
        self.sessions = {}
        self.timeout_seconds = timeout_minutes * 60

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
            'pending_query': None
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

# Singleton instance for the app to share
session_store = SessionManager()
