"""
Gmail API Authentication Test Script
Run this to verify your Gmail API setup is working correctly
"""

import os
import sys

def test_gmail_auth():
    print("=" * 60)
    print("GMAIL API AUTHENTICATION TEST")
    print("=" * 60)
    print()
    
    # Step 1: Check for credentials.json
    print("[1/4] Checking for credentials.json...")
    if os.path.exists('credentials.json'):
        print("✓ credentials.json found!")
    else:
        print("✗ ERROR: credentials.json NOT found")
        print("\nPlease download credentials.json from Google Cloud Console:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Navigate to APIs & Services > Credentials")
        print("3. Create OAuth 2.0 Client ID (Desktop app)")
        print("4. Download and rename to 'credentials.json'")
        print("5. Place it in the same folder as this script")
        return False
    print()
    
    # Step 2: Try to import required libraries
    print("[2/4] Checking dependencies...")
    try:
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from google.auth.transport.requests import Request
        from googleapiclient.discovery import build
        print("✓ All required libraries installed!")
    except ImportError as e:
        print(f"✗ ERROR: Missing library - {e}")
        print("\nPlease install dependencies:")
        print("  pip install -r requirements.txt")
        return False
    print()
    
    # Step 3: Authenticate
    print("[3/4] Authenticating with Gmail...")
    SCOPES = ['https://www.googleapis.com/auth/gmail.modify']
    creds = None
    
    # Check for existing token
    if os.path.exists('token.json'):
        print("  Found existing token.json...")
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # Refresh or create new token
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("  Token expired, refreshing...")
            creds.refresh(Request())
        else:
            print("  No valid token found, starting OAuth flow...")
            print("  → Your browser will open for authentication")
            print("  → Sign in and grant permissions")
            print("  → Return here after authorization")
            print()
            
            try:
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)
                print("\n  ✓ Authentication successful!")
            except Exception as e:
                print(f"\n  ✗ Authentication failed: {e}")
                return False
        
        # Save the token
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
        print("  ✓ token.json saved!")
    else:
        print("  ✓ Valid token found!")
    print()
    
    # Step 4: Test Gmail connection
    print("[4/4] Testing Gmail API connection...")
    try:
        service = build('gmail', 'v1', credentials=creds)
        
        # Get user profile
        profile = service.users().getProfile(userId='me').execute()
        
        print("✓ Successfully connected to Gmail API!")
        print()
        print("Account Information:")
        print(f"  Email Address: {profile['emailAddress']}")
        print(f"  Total Messages: {profile['messagesTotal']:,}")
        print(f"  Total Threads: {profile['threadsTotal']:,}")
        print()
        
        # Test getting unread messages
        results = service.users().messages().list(
            userId='me', 
            q='is:unread',
            maxResults=5
        ).execute()
        
        messages = results.get('messages', [])
        print(f"Unread Messages: {len(messages)} (showing first 5)")
        
        if messages:
            print("\nFirst few unread emails:")
            for i, message in enumerate(messages, 1):
                msg = service.users().messages().get(
                    userId='me', 
                    id=message['id'],
                    format='metadata',
                    metadataHeaders=['From', 'Subject']
                ).execute()
                
                headers = msg['payload']['headers']
                subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
                from_addr = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
                
                print(f"  {i}. From: {from_addr[:50]}")
                print(f"     Subject: {subject[:60]}")
        else:
            print("  (No unread messages)")
        
        print()
        print("=" * 60)
        print("SUCCESS! Gmail API is properly configured")
        print("=" * 60)
        print("\nYou're ready to run resume_filter.py!")
        return True
        
    except Exception as e:
        print(f"✗ ERROR: Failed to connect to Gmail API")
        print(f"  Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure Gmail API is enabled in Google Cloud Console")
        print("2. Check that OAuth consent screen is configured")
        print("3. Verify you're added as a test user")
        print("4. Delete token.json and try authenticating again")
        return False

if __name__ == "__main__":
    print()
    success = test_gmail_auth()
    print()
    
    if not success:
        print("⚠ Setup incomplete - please fix the errors above")
        sys.exit(1)
    else:
        sys.exit(0)
