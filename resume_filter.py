"""
Resume Filter - Automated Job Application Processing
This script processes unread emails from Gmail, matches candidates with job descriptions
from Airtable, scores them, and exports results to Excel.
"""

import os
import base64
import re
from email import message_from_bytes
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import pandas as pd
from pyairtable import Api
from datetime import datetime
import io
import PyPDF2
import docx

# Configuration
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']
AIRTABLE_API_KEY = 'your_airtable_api_key'  # Replace with your API key
AIRTABLE_BASE_ID = 'your_base_id'  # Replace with your base ID
AIRTABLE_TABLE_NAME = 'Job Descriptions'  # Replace with your table name
OUTPUT_FILE = 'candidate_results.xlsx'
RESUMES_FOLDER = 'downloaded_resumes'  # Folder to save resume attachments

class ResumeFilter:
    def __init__(self):
        self.gmail_service = None
        self.airtable_api = None
        self.job_descriptions = []
        self.candidates = []
        
        # Create resumes folder if it doesn't exist
        if not os.path.exists(RESUMES_FOLDER):
            os.makedirs(RESUMES_FOLDER)
            print(f"Created folder: {RESUMES_FOLDER}/")
        
    def authenticate_gmail(self):
        """Authenticate with Gmail API"""
        creds = None
        if os.path.exists('token.json'):
            creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)
            
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
        
        self.gmail_service = build('gmail', 'v1', credentials=creds)
        print("✓ Gmail authentication successful")
    
    def connect_airtable(self):
        """Connect to Airtable and fetch job descriptions"""
        try:
            self.airtable_api = Api(AIRTABLE_API_KEY)
            table = self.airtable_api.table(AIRTABLE_BASE_ID, AIRTABLE_TABLE_NAME)
            records = table.all()
            
            for record in records:
                fields = record['fields']
                self.job_descriptions.append({
                    'id': record['id'],
                    'title': fields.get('Job Title', ''),
                    'description': fields.get('Description', ''),
                    'requirements': fields.get('Requirements', ''),
                    'keywords': fields.get('Keywords', '').lower().split(',') if fields.get('Keywords') else []
                })
            
            print(f"✓ Loaded {len(self.job_descriptions)} job descriptions from Airtable")
        except Exception as e:
            print(f"✗ Error connecting to Airtable: {e}")
            raise
    
    def extract_text_from_pdf(self, file_data):
        """Extract text from PDF attachment"""
        try:
            pdf_file = io.BytesIO(file_data)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
            return text
        except Exception as e:
            print(f"  Warning: Could not extract PDF text: {e}")
            return ""
    
    def extract_text_from_docx(self, file_data):
        """Extract text from DOCX attachment"""
        try:
            doc_file = io.BytesIO(file_data)
            doc = docx.Document(doc_file)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text
        except Exception as e:
            print(f"  Warning: Could not extract DOCX text: {e}")
            return ""
    
    def save_resume(self, file_data, filename, candidate_email):
        """Save resume attachment to disk"""
        try:
            # Create safe filename using email and timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_email = re.sub(r'[^\w\-_\.]', '_', candidate_email.split('@')[0])
            extension = os.path.splitext(filename)[1]
            safe_filename = f"{safe_email}_{timestamp}{extension}"
            
            filepath = os.path.join(RESUMES_FOLDER, safe_filename)
            
            with open(filepath, 'wb') as f:
                f.write(file_data)
            
            print(f"  ✓ Resume saved: {safe_filename}")
            return filepath
        except Exception as e:
            print(f"  Warning: Could not save resume: {e}")
            return None
    
    def get_email_body(self, payload):
        """Extract email body from message payload"""
        body = ""
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    if 'data' in part['body']:
                        body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                        break
                elif 'parts' in part:
                    body = self.get_email_body(part)
                    if body:
                        break
        elif 'body' in payload and 'data' in payload['body']:
            body = base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8')
        
        return body
    
    def extract_attachments(self, message_id, parts):
        """Extract resume attachments from email"""
        attachments = []
        
        for part in parts:
            if part.get('filename'):
                filename = part['filename']
                if filename.lower().endswith(('.pdf', '.doc', '.docx')):
                    if 'body' in part and 'attachmentId' in part['body']:
                        att_id = part['body']['attachmentId']
                        attachment = self.gmail_service.users().messages().attachments().get(
                            userId='me', messageId=message_id, id=att_id
                        ).execute()
                        
                        file_data = base64.urlsafe_b64decode(attachment['data'])
                        attachments.append({
                            'filename': filename,
                            'data': file_data
                        })
            
            if 'parts' in part:
                attachments.extend(self.extract_attachments(message_id, part['parts']))
        
        return attachments
    
    def extract_candidate_info(self, headers, body, resume_text=""):
        """Extract candidate name and email from message and resume"""
        name = ""
        email = ""
        location = ""
        
        # Extract email from headers
        for header in headers:
            if header['name'] == 'From':
                from_field = header['value']
                # Extract email
                email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', from_field)
                if email_match:
                    email = email_match.group(0)
                
                # Extract name from email header
                name_match = re.match(r'([^<]+)', from_field)
                if name_match:
                    name = name_match.group(1).strip().strip('"')
                else:
                    name = email.split('@')[0]
        
        # Try to find better name in resume first (more reliable)
        if resume_text:
            # Look for name patterns in resume (usually at the top)
            resume_lines = resume_text.split('\n')[:10]  # Check first 10 lines
            
            # Pattern for full names at start of resume
            name_patterns = [
                r'^([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\s*$',  # John Doe or John M. Doe
                r'^([A-Z][A-Z\s]+)\s*$',  # JOHN DOE (all caps)
                r'(?:Name|Full Name):\s*([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
            ]
            
            for line in resume_lines:
                line = line.strip()
                for pattern in name_patterns:
                    match = re.match(pattern, line)
                    if match:
                        extracted_name = match.group(1).strip()
                        # Validate it's actually a name (not "Senior Developer" etc)
                        if len(extracted_name.split()) >= 2 and not any(word.lower() in extracted_name.lower() 
                            for word in ['developer', 'engineer', 'manager', 'analyst', 'resume', 'cv', 'curriculum']):
                            name = extracted_name
                            break
                if name and name != email.split('@')[0]:
                    break
            
            # Extract location from resume
            location_patterns = [
                r'(?:Location|Address|City):\s*([A-Z][a-z]+(?:,\s*[A-Z]{2})?(?:,\s*[A-Z][a-z]+)?)',
                r'([A-Z][a-z]+,\s*[A-Z]{2}(?:,\s*[A-Z][a-z]+)?)',  # City, ST, Country
                r'([A-Z][a-z]+,\s*[A-Z][a-z]+(?:,\s*[A-Z][a-z]+)?)',  # City, State, Country
            ]
            
            for line in resume_text.split('\n')[:20]:  # Check first 20 lines
                for pattern in location_patterns:
                    match = re.search(pattern, line)
                    if match:
                        location = match.group(1).strip()
                        break
                if location:
                    break
        
        # If still no good name, try email body
        if not name or name == email.split('@')[0]:
            body_name_patterns = [
                r'(?:my name is|i am|i\'m)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
                r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            ]
            for pattern in body_name_patterns:
                match = re.search(pattern, body, re.MULTILINE | re.IGNORECASE)
                if match:
                    name = match.group(1).strip()
                    break
        
        return name, email, location
    
    def extract_email_datetime(self, headers):
        """Extract the date and time the email was received"""
        for header in headers:
            if header['name'] == 'Date':
                date_str = header['value']
                try:
                    # Parse email date format (RFC 2822)
                    from email.utils import parsedate_to_datetime
                    dt = parsedate_to_datetime(date_str)
                    # Convert to local timezone-aware datetime, then format
                    return dt.strftime("%Y-%m-%d %H:%M:%S")
                except Exception as e:
                    print(f"  Warning: Could not parse date: {e}")
                    return date_str
        return "Unknown"
    
    def is_job_application(self, subject, body):
        """Determine if email is a job application"""
        keywords = [
            'application', 'apply', 'position', 'job', 'resume', 'cv',
            'curriculum vitae', 'opportunity', 'candidate', 'interested in',
            'vacancy', 'opening', 'hire', 'employment'
        ]
        
        text = (subject + " " + body).lower()
        return any(keyword in text for keyword in keywords)
    
    def match_job(self, subject, body, resume_text):
        """Match candidate to best fitting job description"""
        combined_text = (subject + " " + body + " " + resume_text).lower()
        
        best_match = None
        best_score = 0
        
        for job in self.job_descriptions:
            score = 0
            
            # Check if job title is mentioned
            if job['title'].lower() in combined_text:
                score += 3
            
            # Check keywords
            for keyword in job['keywords']:
                if keyword.strip() and keyword.strip() in combined_text:
                    score += 1
            
            # Check requirements
            if job['requirements']:
                req_keywords = job['requirements'].lower().split()
                for keyword in req_keywords:
                    if len(keyword) > 3 and keyword in combined_text:
                        score += 0.5
            
            if score > best_score:
                best_score = score
                best_match = job
        
        return best_match, best_score
    
    def process_emails(self):
        """Process unread emails from Gmail"""
        try:
            # Get unread messages
            results = self.gmail_service.users().messages().list(
                userId='me', q='is:unread', maxResults=100
            ).execute()
            
            messages = results.get('messages', [])
            
            if not messages:
                print("No unread messages found.")
                return
            
            print(f"Processing {len(messages)} unread emails...\n")
            
            for idx, message in enumerate(messages, 1):
                msg_id = message['id']
                msg = self.gmail_service.users().messages().get(
                    userId='me', id=msg_id, format='full'
                ).execute()
                
                headers = msg['payload']['headers']
                subject = next((h['value'] for h in headers if h['name'] == 'Subject'), '')
                
                print(f"[{idx}/{len(messages)}] Processing: {subject[:60]}...")
                
                # Get email body
                body = self.get_email_body(msg['payload'])
                
                # Extract email received date/time
                email_datetime = self.extract_email_datetime(headers)
                
                # Check if it's a job application
                if not self.is_job_application(subject, body):
                    print("  ✗ Not a job application, skipping")
                    # Mark as read
                    self.gmail_service.users().messages().modify(
                        userId='me', id=msg_id,
                        body={'removeLabelIds': ['UNREAD']}
                    ).execute()
                    continue
                
                # Extract attachments first
                attachments = []
                if 'parts' in msg['payload']:
                    attachments = self.extract_attachments(msg_id, msg['payload']['parts'])
                
                # Process resume attachment if exists and extract text
                resume_text = ""
                resume_filename = ""
                resume_filepath = None
                
                if attachments:
                    print(f"  ✓ Found {len(attachments)} attachment(s)")
                    
                    for att in attachments:
                        # Extract text first (before saving) for candidate info extraction
                        if att['filename'].lower().endswith('.pdf'):
                            resume_text = self.extract_text_from_pdf(att['data'])
                            resume_filename = att['filename']
                            print(f"  ✓ Extracted text from PDF ({len(resume_text)} characters)")
                        elif att['filename'].lower().endswith(('.doc', '.docx')):
                            resume_text = self.extract_text_from_docx(att['data'])
                            resume_filename = att['filename']
                            print(f"  ✓ Extracted text from DOCX ({len(resume_text)} characters)")
                        
                        # Now save the resume to disk (we need email first for filename)
                        # We'll save it after extracting candidate info
                        break
                else:
                    print(f"  ⚠ No resume attachment found")
                
                # Extract candidate info (now with resume text for better extraction)
                name, email, location = self.extract_candidate_info(headers, body, resume_text)
                
                # Now save the resume with proper filename
                if attachments and resume_filename:
                    resume_filepath = self.save_resume(attachments[0]['data'], resume_filename, email)
                
                # Match to job description
                matched_job, score = self.match_job(subject, body, resume_text)
                
                # Boost score if resume was attached and read
                if resume_text and len(resume_text) > 100:
                    score += 1
                    print(f"  ✓ Bonus +1 for detailed resume")
                
                if matched_job:
                    self.candidates.append({
                        'Job Title': matched_job['title'],
                        'Name': name,
                        'Email': email,
                        'Location': location if location else 'Not specified',
                        'Date Received': email_datetime,
                        'Resume': resume_filename if resume_filename else 'No attachment',
                        'Resume Path': resume_filepath if resume_filepath else 'N/A',
                        'Score': round(score, 1)
                    })
                    print(f"  ✓ Matched to: {matched_job['title']} (Score: {round(score, 1)})")
                else:
                    # No match, give score of 0
                    self.candidates.append({
                        'Job Title': 'No Match',
                        'Name': name,
                        'Email': email,
                        'Location': location if location else 'Not specified',
                        'Date Received': email_datetime,
                        'Resume': resume_filename if resume_filename else 'No attachment',
                        'Resume Path': resume_filepath if resume_filepath else 'N/A',
                        'Score': 0
                    })
                    print(f"  ✗ No suitable match found (Score: 0)")
                
                # Mark as read
                self.gmail_service.users().messages().modify(
                    userId='me', id=msg_id,
                    body={'removeLabelIds': ['UNREAD']}
                ).execute()
            
            print(f"\n✓ Processed {len(messages)} emails")
            print(f"✓ Found {len(self.candidates)} job applications")
            
        except Exception as e:
            print(f"✗ Error processing emails: {e}")
            raise
    
    def export_to_excel(self):
        """Export candidate data to Excel"""
        if not self.candidates:
            print("No candidates to export.")
            return
        
        df = pd.DataFrame(self.candidates)
        
        # Sort by score (descending) and job title
        df = df.sort_values(['Score', 'Job Title'], ascending=[False, True])
        
        # Create Excel file with formatting
        with pd.ExcelWriter(OUTPUT_FILE, engine='xlsxwriter') as writer:
            df.to_excel(writer, sheet_name='Candidates', index=False)
            
            workbook = writer.book
            worksheet = writer.sheets['Candidates']
            
            # Format header
            header_format = workbook.add_format({
                'bold': True,
                'bg_color': '#4472C4',
                'font_color': 'white',
                'border': 1
            })
            
            # Format cells based on score
            high_score_format = workbook.add_format({'bg_color': '#C6EFCE', 'border': 1})
            low_score_format = workbook.add_format({'bg_color': '#FFC7CE', 'border': 1})
            normal_format = workbook.add_format({'border': 1})
            
            # Apply header format
            for col_num, value in enumerate(df.columns.values):
                worksheet.write(0, col_num, value, header_format)
            
            # Apply conditional formatting for scores
            for row_num in range(1, len(df) + 1):
                score = df.iloc[row_num - 1]['Score']
                row_format = high_score_format if score >= 3 else (low_score_format if score == 0 else normal_format)
                
                for col_num in range(len(df.columns)):
                    worksheet.write(row_num, col_num, df.iloc[row_num - 1, col_num], row_format)
            
            # Set column widths
            worksheet.set_column('A:A', 25)  # Job Title
            worksheet.set_column('B:B', 20)  # Name
            worksheet.set_column('C:C', 30)  # Email
            worksheet.set_column('D:D', 20)  # Location
            worksheet.set_column('E:E', 20)  # Date Received
            worksheet.set_column('F:F', 30)  # Resume
            worksheet.set_column('G:G', 50)  # Resume Path
            worksheet.set_column('H:H', 10)  # Score
        
        print(f"\n✓ Results exported to '{OUTPUT_FILE}'")
        print(f"  - Total candidates: {len(df)}")
        print(f"  - High scores (≥3): {len(df[df['Score'] >= 3])}")
        print(f"  - No match (0): {len(df[df['Score'] == 0])}")
    
    def run(self):
        """Main execution flow"""
        print("=" * 60)
        print("RESUME FILTER - Automated Job Application Processing")
        print("=" * 60)
        print()
        
        try:
            # Step 1: Authenticate with Gmail
            print("[1/4] Authenticating with Gmail...")
            self.authenticate_gmail()
            print()
            
            # Step 2: Connect to Airtable
            print("[2/4] Connecting to Airtable...")
            self.connect_airtable()
            print()
            
            # Step 3: Process emails
            print("[3/4] Processing emails...")
            self.process_emails()
            print()
            
            # Step 4: Export to Excel
            print("[4/4] Exporting results...")
            self.export_to_excel()
            print()
            
            print("=" * 60)
            print("PROCESS COMPLETED SUCCESSFULLY!")
            print("=" * 60)
            
        except Exception as e:
            print(f"\n✗ Fatal error: {e}")
            raise

if __name__ == "__main__":
    filter_app = ResumeFilter()
    filter_app.run()
