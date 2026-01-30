# Gmail OAuth Quick Reference

## 🎯 Quick Setup Checklist

- [ ] Google Cloud project created
- [ ] Gmail API enabled
- [ ] OAuth consent screen configured
- [ ] **OAuth client type: Desktop app** ← IMPORTANT!
- [ ] credentials.json downloaded
- [ ] You added as test user

## 🔑 OAuth Client Types

| Choose This | When | Redirect URI |
|-------------|------|--------------|
| ✅ **Desktop app** | Running script on your computer | Automatic (`http://localhost`) |
| ❌ Web application | Hosting on a web server | Manual (`https://yourdomain.com/callback`) |
| ❌ Mobile | iOS/Android app | Custom URL scheme |

**For this script: Always use Desktop app!**

## 📍 Understanding Redirect URIs

### What is it?
After you approve access, Google needs to know where to send the authorization code back to your app.

### Desktop App (Automatic)
```
Script → Opens browser → You approve → Google redirects to http://localhost:54321
         ↑                                                              ↓
         └──────────────── Script receives code ────────────────────────┘
```

The script automatically:
1. Starts a tiny web server on your computer (localhost)
2. Tells Google "send the code here: http://localhost:XXXX"
3. Receives the code when Google redirects
4. Shuts down the web server

**You don't configure anything - it just works!**

### Web Application (Manual)
```
Script → Opens browser → You approve → Google redirects to https://yoursite.com/callback
                                                                    ↓
                                       Your web server receives code
```

You must:
1. Have a web server with a public URL
2. Add the URL in Google Cloud Console
3. Handle the callback yourself

**This script doesn't need this!**

## 🚨 Common Errors & Fixes

### Error: "redirect_uri_mismatch"

**You see:**
```
Error 400: redirect_uri_mismatch
The redirect URI in the request, http://localhost:54321/,
does not match the ones authorized for the OAuth client.
```

**Cause:** You chose "Web application" instead of "Desktop app"

**Fix (Option 1 - Recommended):**
1. Google Cloud Console → Credentials
2. Delete OAuth 2.0 Client ID
3. Create new → Choose **"Desktop app"**
4. Download new credentials.json

**Fix (Option 2 - Keep Web app):**
1. Edit your OAuth client
2. Add Authorized redirect URIs:
   ```
   http://localhost:8080/
   http://localhost:8090/
   http://localhost:0/
   http://localhost/
   ```
3. Save
4. In script, use fixed port:
   ```python
   creds = flow.run_local_server(port=8080)
   ```

### Error: "Access blocked: This app's request is invalid"

**Cause:** OAuth consent screen not configured

**Fix:**
1. Google Cloud Console → OAuth consent screen
2. Add your Gmail address as Test User
3. Add scope: `https://www.googleapis.com/auth/gmail.modify`

### Error: "invalid_client"

**Cause:** credentials.json is for wrong project or corrupted

**Fix:**
1. Re-download credentials.json from Google Cloud Console
2. Make sure you're in the correct project
3. Verify OAuth client still exists

## 📝 File Naming Rules

| File | Name Must Be | Location |
|------|--------------|----------|
| OAuth credentials | `credentials.json` | Same folder as script |
| Auth token | `token.json` | Auto-created in same folder |

**Case sensitive!** `Credentials.json` won't work.

## 🔐 What Each File Contains

### credentials.json (You download this)
```json
{
  "installed": {
    "client_id": "123-abc.apps.googleusercontent.com",
    "client_secret": "GOCSPX-xxxxx",
    "redirect_uris": ["http://localhost"]
  }
}
```
- **client_id**: Identifies your app to Google
- **client_secret**: Proves you own the app
- **redirect_uris**: Where Google sends the code

### token.json (Auto-generated)
```json
{
  "token": "ya29.xxxxx",
  "refresh_token": "1//xxxxx",
  "token_uri": "https://oauth2.googleapis.com/token",
  "client_id": "123-abc.apps.googleusercontent.com",
  "client_secret": "GOCSPX-xxxxx",
  "scopes": ["https://www.googleapis.com/auth/gmail.modify"]
}
```
- **token**: Your current access token (expires in 1 hour)
- **refresh_token**: Used to get new access tokens
- Automatically refreshed by the script

## 🔄 OAuth Flow in 10 Seconds

```
credentials.json → Script reads it
                     ↓
               Opens browser
                     ↓
              You click "Allow"
                     ↓
           Google sends code to localhost
                     ↓
         Script exchanges code for tokens
                     ↓
              Saves to token.json
                     ↓
                   DONE!
```

## 💡 Pro Tips

1. **First time setup**: Expect browser to open - this is normal
2. **Subsequent runs**: No browser needed, uses token.json
3. **Token expires**: Script auto-refreshes it
4. **Multiple Gmail accounts**: Create separate credentials for each
5. **Security**: Never commit credentials.json or token.json to git

## 🆘 Still Stuck?

Run the test script:
```bash
python test_gmail_auth.py
```

It will tell you exactly what's wrong!

## 📚 Official Documentation

- [OAuth 2.0 Overview](https://developers.google.com/identity/protocols/oauth2)
- [Desktop App Flow](https://developers.google.com/identity/protocols/oauth2/native-app)
- [Gmail API Quickstart](https://developers.google.com/gmail/api/quickstart/python)
