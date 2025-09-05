#!/usr/bin/env python3
"""
SonicScope OAuth2 Setup
Configure OAuth2 credentials for Google and Microsoft authentication
"""

import os

def setup_oauth_credentials():
    """Setup OAuth2 credentials"""
    print("🔐 SonicScope OAuth2 Setup")
    print("=" * 50)
    print("To enable user authentication, you need to configure OAuth2 credentials.")
    print("This allows users to sign in with their Google or Microsoft accounts.\n")
    
    print("📋 Setup Instructions:")
    print("1. For Google OAuth2:")
    print("   - Go to: https://console.developers.google.com/")
    print("   - Create a new project or select existing")
    print("   - Enable Google+ API")
    print("   - Create OAuth2 credentials")
    print("   - Add redirect URI: http://localhost:3000/auth/callback/google")
    print()
    
    print("2. For Microsoft OAuth2:")
    print("   - Go to: https://portal.azure.com/")
    print("   - Register a new application")
    print("   - Add redirect URI: http://localhost:3000/auth/callback/microsoft")
    print("   - Note the Application (client) ID and client secret")
    print()
    
    # Get credentials from user
    print("Enter your OAuth2 credentials (press Enter to skip):")
    print()
    
    google_client_id = input("Google Client ID: ").strip()
    google_client_secret = input("Google Client Secret: ").strip()
    
    microsoft_client_id = input("Microsoft Client ID: ").strip()
    microsoft_client_secret = input("Microsoft Client Secret: ").strip()
    
    # Create .env file
    env_content = f"""# SonicScope OAuth2 Configuration
FLASK_SECRET_KEY=sonicscope_secure_key_{os.urandom(16).hex()}

# Google OAuth2
GOOGLE_CLIENT_ID={google_client_id}
GOOGLE_CLIENT_SECRET={google_client_secret}

# Microsoft OAuth2
MICROSOFT_CLIENT_ID={microsoft_client_id}
MICROSOFT_CLIENT_SECRET={microsoft_client_secret}
"""
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print("\n✅ OAuth2 configuration saved to .env file")
    
    if not google_client_id and not microsoft_client_id:
        print("\n⚠️  No credentials provided - authentication will use demo mode")
        print("Users can still access the system but data won't persist between sessions")
    else:
        print("\n🎉 OAuth2 authentication is now configured!")
        print("Users can sign in with their accounts and have personalized workspaces")
    
    print("\n🚀 Start SonicScope with: python3 sonicscope_app.py")

if __name__ == "__main__":
    setup_oauth_credentials()
