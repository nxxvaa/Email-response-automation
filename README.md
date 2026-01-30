# Resume Filter - Automated Job Application Processing

This Python script automatically processes job applications from Gmail, matches candidates with job descriptions from Airtable, and exports organized results to Excel.

## Features

- ✉️ **Gmail Integration**: Automatically fetches and processes unread emails
- 🎯 **Smart Matching**: Matches candidates to job descriptions using keyword analysis
- 📊 **Airtable Integration**: Fetches job descriptions and requirements from Airtable
- 📝 **Resume Parsing**: Extracts text from PDF and DOCX resume attachments
- 🔍 **Enhanced Extraction**: Intelligently extracts name and location from resumes (more accurate than email headers)
- 💾 **Resume Download**: Automatically saves resume attachments to local folder
- 📅 **Timestamp Tracking**: Records exact date and time each application was received
- 📈 **Excel Export**: Creates formatted Excel file with color-coded scores and comprehensive candidate data
- 🔄 **Auto-filtering**: Ignores non-application emails and marks processed emails as read
- ⚡ **Enhanced Matching**: Candidates with resumes get bonus scoring for better fit assessment

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Gmail API Setup

**Important:** Gmail uses OAuth 2.0 authentication (NOT API keys). You need to download a `credentials.json` file from Google Cloud Console.

**📖 See detailed instructions in:** [`GMAIL_API_SETUP.md`](GMAIL_API_SETUP.md)

**Quick Summary:**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing)
3. Enable the Gmail API
4. Configure OAuth consent screen and add yourself as test user
5. Create OAuth 2.0 Desktop credentials
6. Download the JSON file and rename it to `credentials.json`
7. Place `credentials.json` in the same directory as the script

**Test your setup:**
```bash
python test_gmail_auth.py
```

This will verify your credentials and authenticate your Gmail account. On first run, a browser window will open for you to grant permissions.

### 3. Airtable Setup

1. Create an Airtable base with a table for job descriptions
2. Your table should have these columns:
   - **Job Title** (required): The job position title
   - **Description** (optional): Full job description
   - **Requirements** (optional): Job requirements
   - **Keywords** (optional): Comma-separated keywords for matching (e.g., "python,javascript,react")

3. Get your Airtable credentials:
   - API Key: Go to [Airtable Account](https://airtable.com/account) > Generate API key
   - Base ID: Found in the URL when viewing your base (starts with "app...")
   - Table Name: The name of your job descriptions table

**Note:** Unlike Gmail (which uses OAuth), Airtable uses traditional API keys.
### 4. Configure the Script

Edit `resume_filter.py` and update these variables:

```python
AIRTABLE_API_KEY = 'your_airtable_api_key'
AIRTABLE_BASE_ID = 'your_base_id'
AIRTABLE_TABLE_NAME = 'Job Descriptions'
OUTPUT_FILE = 'candidate_results.xlsx'
RESUMES_FOLDER = 'downloaded_resumes'  # Folder where resumes will be saved
```

### 5. File Structure

After setup, your folder should look like this:

```
your_project_folder/
├── resume_filter.py          # Main script
├── test_gmail_auth.py        # Test script (optional)
├── requirements.txt          # Dependencies
├── README.md                 # This file
├── GMAIL_API_SETUP.md       # Detailed Gmail setup guide
├── .gitignore               # Security file
├── credentials.json         # ⚠️ Download from Google Cloud (DO NOT SHARE)
└── token.json              # 🔄 Auto-generated on first run (DO NOT SHARE)
```

**After running the script:**
```
your_project_folder/
├── ... (files above)
├── downloaded_resumes/      # 📁 Created automatically
│   ├── john_20240130.pdf
│   └── jane_20240130.pdf
└── candidate_results.xlsx   # 📊 Generated output
```

## Usage

### First Run - OAuth Authentication

The first time you run the script, you'll need to authenticate:

```bash
python resume_filter.py
```

**What happens:**
1. 🌐 Your browser will automatically open
2. 🔐 Google will ask you to sign in (use the Gmail account you want to monitor)
3. ⚠️ You may see "Google hasn't verified this app" - this is normal for personal apps
   - Click **"Advanced"**
   - Click **"Go to Resume Filter (unsafe)"**
4. ✅ Click **"Allow"** to grant permissions
5. 🎉 Browser will show "Authentication complete" - you can close it
6. 💾 A `token.json` file is created - future runs won't need browser login!

### Subsequent Runs

Just run the script normally:

```bash
python resume_filter.py
```

No browser popup needed - it uses the saved `token.json`!

### What It Does

1. **Authenticates** with Gmail and Airtable
2. **Fetches** all unread emails from your inbox
3. **Filters** for job application emails (ignores unrelated messages)
4. **Extracts** candidate information from:
   - Email headers (email address, basic name)
   - Email body (additional context)
   - **Resume content** (full name, location) - Most accurate!
5. **Downloads** resume attachments to local folder for permanent storage
6. **Reads** resume content (PDF/DOCX) to extract text for analysis
7. **Matches** each candidate to the best-fitting job description based on email + resume content
8. **Scores** candidates based on keyword matches (bonus +1 for detailed resume)
9. **Exports** results to Excel with:
   - Candidate details (name, email, location)
   - Email received date/time
   - Resume file paths
   - Color-coded scores
10. **Marks** processed emails as read

## Excel Output Format

The generated Excel file contains:

| Job Title | Name | Email | Location | Date Received | Resume | Resume Path | Score |
|-----------|------|-------|----------|---------------|--------|-------------|-------|
| Software Engineer | John Doe | john@email.com | San Francisco, CA | 2024-01-30 14:30:22 | resume.pdf | downloaded_resumes/john_20240130_143022.pdf | 6.5 |
| Data Analyst | Jane Smith | jane@email.com | New York, NY | 2024-01-30 14:30:45 | CV.pdf | downloaded_resumes/jane_20240130_143045.pdf | 4.0 |
| No Match | Bob Wilson | bob@email.com | Not specified | 2024-01-30 14:31:10 | No attachment | N/A | 0 |

**Columns:**
- **Job Title**: Best matching position or "No Match"
- **Name**: Candidate's name (extracted from resume or email)
- **Email**: Candidate's email address
- **Location**: Candidate's location (extracted from resume if available)
- **Date Received**: When the email was received (YYYY-MM-DD HH:MM:SS)
- **Resume**: Original filename of the attachment
- **Resume Path**: Local path to downloaded resume file
- **Score**: Matching score (higher is better)

**Color Coding:**
- 🟢 **Green**: High score (≥3) - Strong match
- 🟡 **White**: Medium score (1-2.9)
- 🔴 **Red**: Zero score - No match

## Scoring System

The script scores candidates based on:
- Job title mentioned in email/resume: +3 points
- Each matching keyword: +1 point
- Each matching requirement: +0.5 points
- **Detailed resume attached (>100 characters)**: +1 bonus point

**Score Interpretation:**
- **6+**: Excellent match with detailed resume
- **4-6**: Very good match
- **3-4**: Good match
- **1-3**: Possible match
- **0**: No match / Not suitable

**Note**: Candidates with resumes receive better analysis and matching because the system can read and analyze their full qualifications, not just the email content.

## Email Detection

The script identifies job applications by looking for keywords like:
- application, apply, position, job
- resume, CV, curriculum vitae
- opportunity, candidate, interested
- vacancy, opening, hire, employment

Emails without these keywords are skipped and not added to the results.

## Resume Download & Storage

### How It Works

When a candidate attaches a resume (PDF or DOCX):

1. **Download**: The script saves the file to `downloaded_resumes/` folder
2. **Rename**: Files are renamed for safety: `{email}_{timestamp}.{extension}`
   - Example: `john_doe_20240130_143022.pdf`
3. **Extract**: Text content is extracted for matching analysis
4. **Reference**: File path is saved in Excel for easy access later

### Benefits

- **Permanent Storage**: Resumes are saved even if emails are deleted
- **Better Matching**: Full resume content is analyzed, not just email text
- **Easy Access**: Click the path in Excel to open the resume
- **Organized**: All resumes in one folder with clear naming
- **Bonus Scoring**: Candidates with detailed resumes get +1 point

### File Management

Resumes are saved with this naming pattern:
```
downloaded_resumes/
├── alice_smith_20240130_091522.pdf
├── bob_jones_20240130_093045.pdf
├── charlie_lee_20240130_095501.docx
└── diana_kim_20240130_101203.pdf
```

**Important**: Keep the `downloaded_resumes/` folder backed up as it contains all candidate resumes!

## Enhanced Candidate Information Extraction

### How the Script Extracts Candidate Data

The script uses a **smart, multi-source approach** to get the most accurate candidate information:

#### 1. Email Headers (Basic Info)
- Email address: Always available
- Name: Sometimes just "firstname.lastname" or email prefix

#### 2. Resume Content (Most Accurate) ✅
When a resume is attached, the script intelligently extracts:

**Name Extraction:**
- Looks at the first 10 lines of the resume (where names usually appear)
- Recognizes patterns like:
  - `John Doe` (at the top of resume)
  - `JOHN DOE` (all caps)
  - `Name: John Doe`
- Validates it's actually a name (not "Senior Developer")

**Location Extraction:**
- Searches first 20 lines for location information
- Recognizes patterns like:
  - `Location: San Francisco, CA`
  - `San Francisco, CA, USA`
  - `City, State` format

#### 3. Email Body (Fallback)
- If resume doesn't have name: "My name is John Doe"
- Less reliable than resume content

### Priority Order:
```
Resume (if attached) → Email Body → Email Header
   ↓                      ↓              ↓
Most Accurate        Somewhat        Least
                     Reliable        Reliable
```

### Example Output:

**With Resume:**
- Name: `John Michael Doe` (extracted from resume header)
- Location: `San Francisco, CA` (extracted from resume)

**Without Resume:**
- Name: `john.doe` (from email address)
- Location: `Not specified`

**Benefits:**
- ✅ More professional, accurate names
- ✅ Location data helps with geographic filtering
- ✅ Better candidate profiles for decision making

## Date & Time Tracking

Every application record includes:
- **Date Received**: The exact date and time the email arrived in your inbox
- **Format**: `YYYY-MM-DD HH:MM:SS` (e.g., `2024-01-30 14:30:22`)
- **Use Cases**: 
  - Track response times
  - Priority sorting (recent applications first)
  - Application deadline management
  - Analyze application volume by time period

## Troubleshooting

### "File credentials.json not found"
- Ensure `credentials.json` is downloaded from Google Cloud Console
- Check it's in the same directory as `resume_filter.py`
- Verify the filename is exactly `credentials.json` (not `credentials (1).json`)

### "Authentication Error" / "Invalid client"
- Delete `token.json` and run the script again to re-authenticate
- Make sure you downloaded the credentials for "Desktop app" (not "Web app")
- Verify OAuth consent screen is configured with your email as test user

### "Access blocked: This app's request is invalid"
- Your OAuth consent screen is not properly configured
- Go to Google Cloud Console > OAuth consent screen
- Add yourself as a test user
- Make sure the Gmail API scope is added: `https://www.googleapis.com/auth/gmail.modify`

### "redirect_uri_mismatch" Error
**Problem**: You created "Web application" instead of "Desktop app" OAuth credentials

**Solution**: Delete the credential and create new one:
1. Go to Google Cloud Console > Credentials
2. Delete the existing OAuth 2.0 Client ID
3. Create new one, choose **"Desktop app"** (NOT Web application)
4. Download new `credentials.json`

**Alternative**: If you want to keep Web application type:
1. Edit the OAuth client in Google Cloud Console
2. Add these Authorized redirect URIs:
   - `http://localhost:8080/`
   - `http://localhost:0/`
3. Save and download updated `credentials.json`

See `GMAIL_API_SETUP.md` for detailed explanation of redirect URIs.

### "Browser doesn't open on first run"
- The script will print a URL in the terminal
- Copy and paste it into your browser manually
- Complete authentication there

### "Authentication Error"
- Delete `token.json` and run the script again to re-authenticate
- Ensure `credentials.json` is in the same directory

### "Airtable Connection Failed"
- Verify your API key is correct
- Check that Base ID and Table Name match your Airtable setup
- Ensure your Airtable table has the correct column names

### "No Emails Processed"
- Check that you have unread emails in your Gmail inbox
- Verify emails contain job application keywords
- Look at console output to see which emails were skipped

### "Cannot Extract Resume Text"
- Ensure resume files are in PDF or DOCX format
- Some encrypted PDFs cannot be parsed
- Resume text extraction is optional; emails will still be processed

### "Resumes Not Downloading"
- Check folder permissions in your working directory
- The script will create `downloaded_resumes/` folder automatically
- Look for error messages in console output about file saving
- Verify disk space is available

### "Resume Path Shows N/A"
- This means the candidate didn't attach a resume
- The application will still be processed but with lower matching accuracy
- Consider reaching out to candidates without resumes separately

## Security Notes

- ⚠️ **Never share** your `credentials.json` or `token.json` files
- ⚠️ **Never commit** API keys to version control
- ⚠️ Add these to `.gitignore`:
  ```
  credentials.json
  token.json
  *.xlsx
  ```

## Customization

### Add More File Types
Edit the `extract_attachments` method to support more file extensions:
```python
if filename.lower().endswith(('.pdf', '.doc', '.docx', '.txt')):
```

### Change Scoring Algorithm
Modify the `match_job` method to adjust point values or add new criteria.

### Filter by Date
Add date filtering to the Gmail query:
```python
q='is:unread after:2024/01/01'
```

## Support

If you encounter issues:
1. Check console output for detailed error messages
2. Verify all configuration values are correct
3. Ensure all dependencies are installed
4. Test Gmail and Airtable connections independently

## License

This script is provided as-is for automated resume processing.
