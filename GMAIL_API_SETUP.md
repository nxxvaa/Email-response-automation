# Gmail API Setup Guide - Complete Instructions

## Understanding Gmail Authentication

Gmail uses **OAuth 2.0** authentication, NOT API keys. Here's what you need:

1. **credentials.json** - Downloaded from Google Cloud Console (contains client ID and secret)
2. **token.json** - Generated automatically on first run (stores your access token)

You do NOT need to manually enter API keys or client secrets in the code!

---

## Step-by-Step Setup

### Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **"Select a project"** at the top
3. Click **"NEW PROJECT"**
4. Enter a project name (e.g., "Resume Filter")
5. Click **"CREATE"**

![Create Project](https://i.imgur.com/example1.png)

---

### Step 2: Enable Gmail API

1. Make sure your new project is selected (check top bar)
2. Go to **"APIs & Services"** > **"Library"** (left sidebar)
3. Search for **"Gmail API"**
4. Click on **"Gmail API"**
5. Click the blue **"ENABLE"** button

![Enable API](https://i.imgur.com/example2.png)

---

### Step 3: Configure OAuth Consent Screen

Before creating credentials, you need to set up the consent screen:

1. Go to **"APIs & Services"** > **"OAuth consent screen"** (left sidebar)
2. Select **"External"** (unless you have a Google Workspace)
3. Click **"CREATE"**

4. **Fill in required fields:**
   - App name: `Resume Filter`
   - User support email: Your email
   - Developer contact: Your email
   
5. Click **"SAVE AND CONTINUE"**

6. **Scopes page:**
   - Click **"ADD OR REMOVE SCOPES"**
   - Search for "Gmail API"
   - Check: `https://www.googleapis.com/auth/gmail.modify`
   - Click **"UPDATE"**
   - Click **"SAVE AND CONTINUE"**

7. **Test users page:**
   - Click **"ADD USERS"**
   - Enter YOUR Gmail address (the one you'll use)
   - Click **"ADD"**
   - Click **"SAVE AND CONTINUE"**

8. Click **"BACK TO DASHBOARD"**

---

### Step 4: Create OAuth 2.0 Credentials

1. Go to **"APIs & Services"** > **"Credentials"** (left sidebar)
2. Click **"+ CREATE CREDENTIALS"** at the top
3. Select **"OAuth client ID"**

4. **Configure the client:**
   - Application type: Select **"Desktop app"**
   - Name: `Resume Filter Desktop`
   
5. **IMPORTANT - Authorized redirect URIs:**
   
   **For Desktop app type**, Google automatically configures the redirect URIs for you:
   - `http://localhost` 
   - `urn:ietf:wg:oauth:2.0:oob`
   
   You **DO NOT** need to manually add redirect URIs for Desktop apps - Google handles this!
   
   **Note**: If you accidentally chose "Web application" instead of "Desktop app":
   - Delete the credential and start over
   - OR manually add these redirect URIs:
     - `http://localhost:8080/`
     - `http://localhost:8090/`
     - `http://localhost:0/`
   
6. Click **"CREATE"**

7. **Download credentials:**
   - A popup appears with your client ID and secret
   - Click **"DOWNLOAD JSON"**
   - Save the file

**Why Desktop App?**
- Desktop apps use local redirect URIs (localhost)
- The script starts a temporary local server to receive the OAuth callback
- No need to configure external redirect URIs!

---

### Step 5: Place Credentials File

1. Rename the downloaded file to exactly: `credentials.json`
2. Place it in the same folder as `resume_filter.py`

Your folder structure should look like:
```
your_project_folder/
├── resume_filter.py
├── credentials.json          ← This file!
├── requirements.txt
└── README.md
```

**IMPORTANT:** The file MUST be named exactly `credentials.json` (not `credentials (1).json` or `client_secret_xxx.json`)

---

Your `credentials.json` will look like this (this is automatically created by Google):

```json
{
  "installed": {
    "client_id": "xxxxx.apps.googleusercontent.com",
    "project_id": "resume-filter-xxxxx",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "client_secret": "GOCSPX-xxxxxxxxxxxxx",
    "redirect_uris": ["http://localhost", "urn:ietf:wg:oauth:2.0:oob"]
  }
}
```

**You don't need to edit this file!** The script reads it automatically.

---

## Understanding Redirect URIs

### What is a Redirect URI?

When you authenticate with Google, here's what happens:

1. Script opens browser → Google login page
2. You sign in and click "Allow"
3. **Google redirects browser back to your app** ← This is the redirect URI
4. Script receives the authorization code and exchanges it for access token

### For Desktop Apps (What We're Using)

The redirect URI is `http://localhost` or `http://localhost:{random_port}` because:
- The script starts a **temporary local web server** on your computer
- Google redirects to this local server (not the internet)
- The script catches the response and extracts the authorization code
- Then it shuts down the local server

**This happens automatically when you run:**
```python
flow.run_local_server(port=0)  # port=0 means "use any available port"
```

### If You See Redirect URI Mismatch Error

If you get an error like "redirect_uri_mismatch", it means:

**Problem**: You chose "Web application" instead of "Desktop app"

**Solution**:
1. Delete the OAuth client in Google Cloud Console
2. Create a new one
3. Choose **"Desktop app"** (not "Web application")
4. Download the new `credentials.json`

**OR** if you must use "Web application":

Add these Authorized redirect URIs in Google Cloud Console:
```
http://localhost:8080/
http://localhost:8090/
http://localhost:0/
http://localhost/
```

Then modify the script to use a fixed port:
```python
# Change this line in resume_filter.py:
creds = flow.run_local_server(port=8080)  # Use fixed port instead of port=0
```

---

## Why Desktop App vs Web Application?

| Type | Use Case | Redirect URI | Best For |
|------|----------|--------------|----------|
| **Desktop app** | Apps running on user's computer | `http://localhost` (automatic) | ✅ This script |
| Web application | Apps hosted on a server | `https://yourdomain.com/callback` | Web services |
| Mobile app | Apps on iOS/Android | Custom URL scheme | Mobile apps |
| TV/Device | Limited input devices | Device code flow | Smart TVs, etc. |

**For this script, always use Desktop app!**

---

## What's Inside credentials.json

## First Run - Authentication Flow

When you run the script for the first time:

```bash
python resume_filter.py
```

### Visual Flow Diagram:

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. Script reads credentials.json                                │
│    (contains client_id & client_secret)                         │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 2. Script starts local web server on http://localhost:XXXX      │
│    (XXXX is a random available port)                            │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 3. Browser opens automatically                                  │
│    URL: https://accounts.google.com/o/oauth2/auth?...          │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 4. You sign in with Gmail                                       │
│    (Use the account you want to monitor)                        │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 5. Google shows permissions screen                              │
│    "Resume Filter wants to access your Gmail"                   │
│    - Read, compose, send, and permanently delete mail           │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 6. You click "Allow"                                            │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 7. Google redirects to: http://localhost:XXXX/?code=AUTH_CODE   │
│    (Your local web server receives this)                        │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 8. Script exchanges AUTH_CODE for access token                  │
│    Sends: client_id + client_secret + AUTH_CODE                 │
│    Gets: access_token + refresh_token                           │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 9. Script saves tokens to token.json                            │
│    (Future runs will use this file - no browser needed!)        │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 10. Script closes local web server                              │
│     Browser shows: "The authentication flow has completed"      │
└─────────────────────────────────────────────────────────────────┘
```

### What Happens:

1. **Browser Opens Automatically**
   - A browser window opens to Google's login page
   - You'll see: "Resume Filter wants to access your Google Account"

2. **Sign In**
   - Sign in with the Gmail account you added as a test user
   - If you see "Google hasn't verified this app" warning:
     - Click **"Advanced"**
     - Click **"Go to Resume Filter (unsafe)"** - this is normal for personal apps!

3. **Grant Permissions**
   - You'll see: "Resume Filter wants to access your Gmail"
   - Review the permissions (read, compose, send, and delete email)
   - Click **"Allow"**

4. **Success!**
   - The browser shows: "The authentication flow has completed"
   - Close the browser
   - Return to your terminal

5. **token.json Created**
   - The script automatically creates `token.json`
   - This file stores your access token
   - Future runs won't require browser login!

---

## File Structure After First Run

```
your_project_folder/
├── resume_filter.py
├── credentials.json          ← Downloaded from Google Cloud
├── token.json               ← Created automatically on first run
├── requirements.txt
├── README.md
└── downloaded_resumes/      ← Created automatically when processing
    └── (resumes saved here)
```

---

## Security Notes

### ⚠️ NEVER SHARE THESE FILES:

1. **credentials.json** - Contains your OAuth client secret
2. **token.json** - Contains your access token to Gmail

### Recommended .gitignore:

```
credentials.json
token.json
downloaded_resumes/
*.xlsx
```

### If You Accidentally Share These Files:

**For credentials.json:**
1. Go to Google Cloud Console
2. Navigate to "Credentials"
3. Find your OAuth 2.0 Client ID
4. Click the trash icon to delete it
5. Create a new one and download new credentials.json

**For token.json:**
1. Simply delete the file
2. Run the script again to re-authenticate

---

## Common Issues & Solutions

### Issue: "redirect_uri_mismatch" Error

**Cause**: You created a "Web application" OAuth client instead of "Desktop app"

**Solution 1 - Recommended** (Start over with correct type):
1. Go to Google Cloud Console > Credentials
2. Delete the existing OAuth 2.0 Client ID
3. Create a new one, choose **"Desktop app"**
4. Download new `credentials.json`
5. Replace the old one in your project folder

**Solution 2** (Fix existing Web application):
1. Go to Google Cloud Console > Credentials
2. Click on your OAuth 2.0 Client ID
3. Under "Authorized redirect URIs", add:
   - `http://localhost:8080/`
   - `http://localhost:8090/`
   - `http://localhost:0/`
   - `http://localhost/`
4. Click "SAVE"
5. Download updated `credentials.json`

**Solution 3** (Modify the script):
```python
# In resume_filter.py, find this line:
creds = flow.run_local_server(port=0)

# Change to:
creds = flow.run_local_server(port=8080)
```

### Issue: "The redirect URI in the request did not match"

**Solution**: Same as redirect_uri_mismatch above. You need to either:
- Use "Desktop app" type (recommended)
- Add localhost URIs to Web application

### Issue: "File credentials.json not found"

**Solution:**
- Make sure `credentials.json` is in the same folder as the script
- Check the filename is exactly `credentials.json` (not `credentials (1).json`)

### Issue: "Access blocked: This app's request is invalid"

**Solution:**
- Your app is not properly configured in OAuth consent screen
- Go back to Step 3 and add yourself as a test user
- Make sure you added the correct Gmail scope

### Issue: "The requested scope has not been approved"

**Solution:**
- In OAuth consent screen, make sure you added the scope:
  `https://www.googleapis.com/auth/gmail.modify`

### Issue: "Token has been expired or revoked"

**Solution:**
1. Delete `token.json`
2. Run the script again
3. Complete the authentication flow again

### Issue: "Browser doesn't open on first run"

**Solution:**
- The script will print a URL in the terminal
- Copy and paste it into your browser manually
- Complete the authentication in the browser

---

## Testing Your Setup

Run this simple test script to verify everything works:

```python
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import os

SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

if os.path.exists('credentials.json'):
    print("✓ credentials.json found")
else:
    print("✗ credentials.json NOT found - download it from Google Cloud Console")
    exit()

if os.path.exists('token.json'):
    print("✓ token.json found (already authenticated)")
    creds = Credentials.from_authorized_user_file('token.json', SCOPES)
else:
    print("⚠ token.json not found - starting authentication...")
    flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
    creds = flow.run_local_server(port=0)
    with open('token.json', 'w') as token:
        token.write(creds.to_json())
    print("✓ token.json created!")

try:
    service = build('gmail', 'v1', credentials=creds)
    profile = service.users().getProfile(userId='me').execute()
    print(f"\n✓ Successfully connected to Gmail!")
    print(f"  Email: {profile['emailAddress']}")
    print(f"  Total messages: {profile['messagesTotal']}")
except Exception as e:
    print(f"\n✗ Error connecting to Gmail: {e}")
```

Save this as `test_gmail_auth.py` and run it to verify your setup!

---

## Why OAuth Instead of API Keys?

Gmail uses OAuth because:
- **Security**: No password sharing
- **Granular permissions**: You control what the app can access
- **Revocable**: You can revoke access anytime from your Google Account
- **Audit trail**: Google tracks all app access

API keys are for public APIs - Gmail contains private data so requires OAuth!

---

## Revoking Access

If you want to revoke the app's access to your Gmail:

1. Go to [Google Account Security](https://myaccount.google.com/permissions)
2. Find "Resume Filter" in the list
3. Click on it
4. Click **"Remove Access"**

The app will stop working until you re-authenticate.

---

## Summary Checklist

- [ ] Created Google Cloud Project
- [ ] Enabled Gmail API
- [ ] Configured OAuth consent screen
- [ ] Added yourself as test user
- [ ] Created OAuth 2.0 Desktop credentials
- [ ] Downloaded and renamed to `credentials.json`
- [ ] Placed `credentials.json` in project folder
- [ ] Ran script and completed browser authentication
- [ ] Verified `token.json` was created
- [ ] Added sensitive files to `.gitignore`

Once all checked, you're ready to run the resume filter!
