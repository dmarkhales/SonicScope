#!/usr/bin/env python3
"""
SonicScope Authentication Module
OAuth2 integration for user accounts and data persistence
"""

import os
import json
import secrets
from datetime import datetime, timedelta
from functools import wraps
from flask import session, request, redirect, url_for, jsonify
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class SonicScopeAuth:
    def __init__(self, app):
        self.app = app
        self.users_db = 'users.json'
        self.oauth_providers = {
            'google': {
                'client_id': os.getenv('GOOGLE_CLIENT_ID', ''),
                'client_secret': os.getenv('GOOGLE_CLIENT_SECRET', ''),
                'auth_url': 'https://accounts.google.com/o/oauth2/auth',
                'token_url': 'https://oauth2.googleapis.com/token',
                'user_info_url': 'https://www.googleapis.com/oauth2/v2/userinfo',
                'scope': 'openid email profile'
            },
            'microsoft': {
                'client_id': os.getenv('MICROSOFT_CLIENT_ID', ''),
                'client_secret': os.getenv('MICROSOFT_CLIENT_SECRET', ''),
                'auth_url': 'https://login.microsoftonline.com/common/oauth2/v2.0/authorize',
                'token_url': 'https://login.microsoftonline.com/common/oauth2/v2.0/token',
                'user_info_url': 'https://graph.microsoft.com/v1.0/me',
                'scope': 'openid email profile'
            }
        }
        self.init_users_db()
    
    def init_users_db(self):
        """Initialize users database"""
        if not os.path.exists(self.users_db):
            with open(self.users_db, 'w') as f:
                json.dump({}, f)
    
    def get_user(self, user_id):
        """Get user data"""
        try:
            with open(self.users_db, 'r') as f:
                users = json.load(f)
                return users.get(user_id)
        except:
            return None
    
    def save_user(self, user_data):
        """Save user data"""
        try:
            with open(self.users_db, 'r') as f:
                users = json.load(f)
        except:
            users = {}
        
        users[user_data['id']] = user_data
        
        with open(self.users_db, 'w') as f:
            json.dump(users, f, indent=2)
    
    def get_auth_url(self, provider):
        """Generate OAuth2 authorization URL"""
        if provider not in self.oauth_providers:
            return None
        
        config = self.oauth_providers[provider]
        state = secrets.token_urlsafe(32)
        session['oauth_state'] = state
        session['oauth_provider'] = provider
        
        params = {
            'client_id': config['client_id'],
            'response_type': 'code',
            'scope': config['scope'],
            'redirect_uri': request.url_root + f'auth/callback/{provider}',
            'state': state
        }
        
        query_string = '&'.join([f'{k}={v}' for k, v in params.items()])
        return f"{config['auth_url']}?{query_string}"
    
    def handle_callback(self, provider, code, state):
        """Handle OAuth2 callback"""
        if state != session.get('oauth_state'):
            return None, 'Invalid state parameter'
        
        if provider not in self.oauth_providers:
            return None, 'Invalid provider'
        
        config = self.oauth_providers[provider]
        
        # Exchange code for token
        token_data = {
            'client_id': config['client_id'],
            'client_secret': config['client_secret'],
            'code': code,
            'grant_type': 'authorization_code',
            'redirect_uri': request.url_root + f'auth/callback/{provider}'
        }
        
        try:
            token_response = requests.post(config['token_url'], data=token_data)
            token_response.raise_for_status()
            tokens = token_response.json()
            
            # Get user info
            headers = {'Authorization': f"Bearer {tokens['access_token']}"}
            user_response = requests.get(config['user_info_url'], headers=headers)
            user_response.raise_for_status()
            user_info = user_response.json()
            
            # Create user data
            user_data = {
                'id': user_info.get('id') or user_info.get('sub'),
                'email': user_info.get('email'),
                'name': user_info.get('name') or user_info.get('displayName'),
                'picture': user_info.get('picture'),
                'provider': provider,
                'created_at': datetime.now().isoformat(),
                'last_login': datetime.now().isoformat(),
                'settings': {
                    'theme': 'light',
                    'color_scheme': 'blue',
                    'notifications': True,
                    'auto_enhancement': True
                },
                'audio_files': [],
                'action_items': []
            }
            
            # Check if user exists
            existing_user = self.get_user(user_data['id'])
            if existing_user:
                existing_user['last_login'] = datetime.now().isoformat()
                existing_user['name'] = user_data['name']
                existing_user['picture'] = user_data['picture']
                user_data = existing_user
            
            self.save_user(user_data)
            return user_data, None
            
        except Exception as e:
            return None, str(e)

def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """Get current logged-in user"""
    if 'user_id' not in session:
        return None
    
    auth = SonicScopeAuth(None)
    return auth.get_user(session['user_id'])
