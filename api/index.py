import random
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

app = FastAPI()

# --- CORS ---
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- DATABASE ---
MONGO_URI = os.getenv("MONGO_URI")
client = AsyncIOMotorClient(MONGO_URI)
db = client.exam_db
collection = db.submissions

# --- CONSTANTS ---
EXAM_SIZE = 20  # STRICTLY SERVE AND GRADE 20 QUESTIONS

# --- DATA MODELS ---
class UserDetails(BaseModel):
    full_name: str
    email_address: EmailStr
    phone_number: str
    current_location: str
    linkedin_profile_url: str
    current_university_or_occupation: str
    selected_track: str  # 'cybersecurity' or 'data_analyst'

class ExamSubmission(BaseModel):
    user_details: UserDetails
    answers: dict[str, str]

# ==============================================================================
#                             QUESTION BANK
# ==============================================================================

CYBER_QUESTIONS = [
    {"id": "cyb_1", "question": "A security analyst detects repeated failed SSH logins from one IP. What is the BEST immediate response?", "options": {"A": "Disable the user account", "B": "Implement Wi-Fi MAC filtering", "C": "Block the IP on the firewall", "D": "Update SSH to the latest version"}, "correct": "C"},
    {"id": "cyb_2", "question": "Encryption-at-rest is what type of control?", "options": {"A": "Physical", "B": "Administrative", "C": "Detective", "D": "Technical"}, "correct": "D"},
    {"id": "cyb_3", "question": "If an attacker steals a user’s password but MFA is enabled, which risk remains?", "options": {"A": "DoS", "B": "Password spraying", "C": "Session hijacking", "D": "ARP poisoning"}, "correct": "C"},
    {"id": "cyb_4", "question": "A wireless network appears with the same SSID as the company’s official Wi-Fi. What attack is it?", "options": {"A": "Rogue AP", "B": "Evil twin", "C": "De-auth attack", "D": "MAC spoofing"}, "correct": "B"},
    {"id": "cyb_5", "question": "What principle states that users should only have permissions necessary for their job?", "options": {"A": "Separation of duties", "B": "Least privilege", "C": "Mandatory access control", "D": "Need-to-know"}, "correct": "B"},
    {"id": "cyb_6", "question": "Which tool detects unauthorized file changes?", "options": {"A": "SIEM", "B": "IDS", "C": "FIM (File Integrity Monitoring)", "D": "NAC"}, "correct": "C"},
    {"id": "cyb_7", "question": "A user receives an email asking for urgent payment. What should they do FIRST?", "options": {"A": "Delete it", "B": "Report it to the security team", "C": "Pay the invoice", "D": "Block the sender"}, "correct": "B"},
    {"id": "cyb_8", "question": "Which attack redirects DNS queries to malicious servers?", "options": {"A": "Cross-site scripting", "B": "DNS poisoning", "C": "SQL injection", "D": "Port scanning"}, "correct": "B"},
    {"id": "cyb_9", "question": "A jump server primarily improves:", "options": {"A": "Network speed", "B": "Encryption", "C": "Access control and auditing", "D": "Storage redundancy"}, "correct": "C"},
    {"id": "cyb_10", "question": "What type of malware records keystrokes?", "options": {"A": "Worm", "B": "Ransomware", "C": "Keylogger", "D": "Botnet"}, "correct": "C"},
    {"id": "cyb_11", "question": "Which port does LDAPS use?", "options": {"A": "389", "B": "443", "C": "636", "D": "1433"}, "correct": "C"},
    {"id": "cyb_12", "question": "After a vulnerability scan, what should happen NEXT?", "options": {"A": "Patch every finding immediately", "B": "Prioritize remediation based on business impact", "C": "Ignore medium-risk issues", "D": "Disable affected servers"}, "correct": "B"},
    {"id": "cyb_13", "question": "A smart card is an example of:", "options": {"A": "Something you know", "B": "Something you have", "C": "Something you are", "D": "Somewhere you are"}, "correct": "B"},
    {"id": "cyb_14", "question": "Which protocol is the MOST secure for remote admin?", "options": {"A": "Telnet", "B": "SSH", "C": "FTP", "D": "HTTP"}, "correct": "B"},
    {"id": "cyb_15", "question": "A system displays its software version and OS in responses. This is known as:", "options": {"A": "Session fixation", "B": "Banner grabbing exposure", "C": "Cookie poisoning", "D": "Password reuse"}, "correct": "B"},
    {"id": "cyb_16", "question": "Which malware hides inside the OS to maintain persistent, stealthy access?", "options": {"A": "Trojan", "B": "Worm", "C": "Rootkit", "D": "Spyware"}, "correct": "C"},
    {"id": "cyb_17", "question": "Which framework uses Identify, Protect, Detect, Respond, Recover?", "options": {"A": "ISO 27001", "B": "COBIT", "C": "NIST CSF", "D": "CIS Controls"}, "correct": "C"},
    {"id": "cyb_18", "question": "Hashing passwords without salting increases the risk of:", "options": {"A": "DoS attacks", "B": "Rainbow table attacks", "C": "Man-in-the-middle attacks", "D": "Phishing"}, "correct": "B"},
    {"id": "cyb_19", "question": "Which principle protects data from unauthorized modification?", "options": {"A": "Confidentiality", "B": "Integrity", "C": "Availability", "D": "Non-repudiation"}, "correct": "B"},
    {"id": "cyb_20", "question": "What prevents ransomware from encrypting backups stored on the network?", "options": {"A": "Strong passwords", "B": "Offline/offsite backups", "C": "Audit logs", "D": "VLAN segmentation"}, "correct": "B"},
    {"id": "cyb_21", "question": "Which concept ensures users cannot deny actions they performed?", "options": {"A": "Authenticity", "B": "Non-repudiation", "C": "Authorization", "D": "Integrity"}, "correct": "B"},
    {"id": "cyb_22", "question": "Which tool is commonly used to discover open ports?", "options": {"A": "Wireshark", "B": "Metasploit", "C": "Burp Suite", "D": "Nmap"}, "correct": "D"},
    {"id": "cyb_23", "question": "Confidentiality ensures:", "options": {"A": "Data is available when needed", "B": "Only authorized users can read data", "C": "Data cannot be changed", "D": "Users cannot deny actions"}, "correct": "B"},
    {"id": "cyb_24", "question": "What BEST protects a user on public Wi-Fi?", "options": {"A": "Firewall", "B": "VPN", "C": "WPS", "D": "Antivirus"}, "correct": "B"},
    {"id": "cyb_25", "question": "Traffic scanning reveals multiple outbound SMB connections to random IPs. This MOST likely indicates:", "options": {"A": "Data exfiltration", "B": "A worm spreading", "C": "Port scanning", "D": "Credential harvesting"}, "correct": "B"},
    {"id": "cyb_26", "question": "What is the FIRST step in incident response?", "options": {"A": "Containment", "B": "Preparation", "C": "Eradication", "D": "Recovery"}, "correct": "B"},
    {"id": "cyb_27", "question": "Trying every possible password combination is:", "options": {"A": "Dictionary attack", "B": "Brute-force attack", "C": "Rainbow attack", "D": "Side-channel attack"}, "correct": "B"},
    {"id": "cyb_28", "question": "A user logs in from Nigeria and 5 minutes later from China. This is:", "options": {"A": "Password spraying", "B": "Geolocation anomaly", "C": "Replay attack", "D": "Tailgating"}, "correct": "B"},
    {"id": "cyb_29", "question": "Directory authentication over a secure channel uses:", "options": {"A": "DNSSEC", "B": "LDAPS", "C": "RADIUS", "D": "SAML"}, "correct": "B"},
    {"id": "cyb_30", "question": "Which mechanism ensures logs cannot be changed after creation?", "options": {"A": "Role-based access", "B": "Immutable logging", "C": "Snapshotting", "D": "Mirroring"}, "correct": "B"},
    {"id": "cyb_31", "question": "Which malware disguises itself as legitimate software?", "options": {"A": "Worm", "B": "Trojan", "C": "Rootkit", "D": "Keylogger"}, "correct": "B"},
    {"id": "cyb_32", "question": "A company uses multiple overlapping controls. This is known as:", "options": {"A": "Zero trust", "B": "Obfuscation", "C": "Defense in depth", "D": "Hardening"}, "correct": "C"},
    {"id": "cyb_33", "question": "Public-key cryptography uses:", "options": {"A": "Two private keys", "B": "One key shared by all users", "C": "One public + one private key", "D": "Multiple symmetric keys"}, "correct": "C"},
    {"id": "cyb_34", "question": "Periodic reviews that remove old privileges are known as:", "options": {"A": "Biometrics", "B": "ACL provisioning", "C": "Access recertification", "D": "RBAC"}, "correct": "C"},
    {"id": "cyb_35", "question": "A popup claims “Pay now or authorities will arrest you.” This is:", "options": {"A": "Spear phishing", "B": "Vishing", "C": "Scareware", "D": "Shoulder surfing"}, "correct": "C"},
    {"id": "cyb_36", "question": "Which wireless encryption is MOST secure?", "options": {"A": "WEP", "B": "WPA", "C": "WPA2", "D": "WPA3"}, "correct": "D"},
    {"id": "cyb_37", "question": "Proper input validation prevents:", "options": {"A": "Replay attacks", "B": "Injection attacks", "C": "DDoS", "D": "Traffic sniffing"}, "correct": "B"},
    {"id": "cyb_38", "question": "A device that separates network segments and filters traffic is a:", "options": {"A": "Hub", "B": "Switch", "C": "Firewall", "D": "Repeater"}, "correct": "C"},
    {"id": "cyb_39", "question": "What BEST restricts access to a server room?", "options": {"A": "Password", "B": "CCTV", "C": "Biometrics or smart locks", "D": "Antivirus"}, "correct": "C"},
    {"id": "cyb_40", "question": "A botnet floods a server with traffic. What type of attack is this?", "options": {"A": "Brute-force", "B": "SQL injection", "C": "Kerberoasting", "D": "DDoS"}, "correct": "D"}
]

DATA_QUESTIONS = [
    {"id": "da_1", "question": "You receive a dataset with missing values in a critical column. What is the MOST appropriate first step?", "options": {"A": "Delete all rows with missing values", "B": "Replace all missing values with zero", "C": "Perform exploratory analysis to determine the pattern of missingness", "D": "Fill missing values with median immediately"}, "correct": "C"},
    {"id": "da_2", "question": "Which SQL clause is used to filter aggregated results?", "options": {"A": "WHERE", "B": "HAVING", "C": "GROUP BY", "D": "DISTINCT"}, "correct": "B"},
    {"id": "da_3", "question": "You need to find outliers in a numerical column. Which method is most appropriate?", "options": {"A": "Filtering unique values", "B": "IQR (Interquartile Range)", "C": "Counting NULLs", "D": "Sorting alphabetically"}, "correct": "B"},
    {"id": "da_4", "question": "In Excel, which function would you use to check if two cells contain exactly the same text, ignoring case?", "options": {"A": "MATCH", "B": "EXACT", "C": "LOWER", "D": "IF"}, "correct": "B"},
    {"id": "da_5", "question": "What does SQL INNER JOIN return?", "options": {"A": "Only unmatched rows", "B": "All rows in both tables", "C": "Rows that match in both tables", "D": "Duplicates removed"}, "correct": "C"},
    {"id": "da_6", "question": "You want to calculate the rolling 7-day average in Pandas. Which function should be used?", "options": {"A": "df.mean(7)", "B": "df.window(7)", "C": "df.rolling(7).mean()", "D": "df.groupby(7).mean()"}, "correct": "C"},
    {"id": "da_7", "question": "In a dashboard, too many colors usually results in:", "options": {"A": "Higher accuracy", "B": "Better category separation", "C": "Visual overload", "D": "Faster performance"}, "correct": "C"},
    {"id": "da_8", "question": "A column called “Price” contains strings like \"$1,200\". What is the correct approach?", "options": {"A": "Delete the column", "B": "Convert the column to numeric after removing symbols", "C": "Multiply the values by 100", "D": "Change delimiter"}, "correct": "B"},
    {"id": "da_9", "question": "Which SQL function removes duplicates?", "options": {"A": "DELETE", "B": "DISTINCT", "C": "UNIQUE", "D": "DROP"}, "correct": "B"},
    {"id": "da_10", "question": "A data analyst needs to identify customer churn patterns. What type of analytics is this?", "options": {"A": "Descriptive", "B": "Diagnostic", "C": "Predictive", "D": "Real-time"}, "correct": "C"},
    {"id": "da_11", "question": "You want to merge two datasets in Pandas where keys share different column names. What technique is correct?", "options": {"A": "df.merge(left_on=..., right_on=...)", "B": "df.concat()", "C": "df.join() without parameters", "D": "df.append()"}, "correct": "A"},
    {"id": "da_12", "question": "Which chart is BEST for showing distribution of a continuous variable?", "options": {"A": "Line chart", "B": "Histogram", "C": "Pie chart", "D": "Bar chart"}, "correct": "B"},
    {"id": "da_13", "question": "What is the main purpose of a primary key in SQL?", "options": {"A": "Speed up queries", "B": "Ensure uniqueness", "C": "Allow nulls", "D": "Store numerical values"}, "correct": "B"},
    {"id": "da_14", "question": "Which function in Excel is best for creating dynamic aggregations?", "options": {"A": "SUMIF(S)", "B": "VLOOKUP", "C": "TEXT", "D": "RAND"}, "correct": "A"},
    {"id": "da_15", "question": "Which command returns the number of rows in a table?", "options": {"A": "SELECT COUNT()", "B": "SELECT TOTAL", "C": "SELECT LENGTH", "D": "SELECT SUM()"}, "correct": "A"},
    {"id": "da_16", "question": "What is the primary goal of data normalization in SQL?", "options": {"A": "Add more tables", "B": "Reduce duplication and improve consistency", "C": "Make queries faster", "D": "Convert numeric data to strings"}, "correct": "B"},
    {"id": "da_17", "question": "A scatter plot is most useful for:", "options": {"A": "Comparing categories", "B": "Understanding relationships between two variables", "C": "Showing part-to-whole", "D": "Displaying trends over time"}, "correct": "B"},
    {"id": "da_18", "question": "Which of the following BEST measures central tendency when data has extreme outliers?", "options": {"A": "Mean", "B": "Mode", "C": "Median", "D": "Range"}, "correct": "C"},
    {"id": "da_19", "question": "A CSV file loads with incorrect column separation. What is the likely issue?", "options": {"A": "Wrong delimiter", "B": "Missing header", "C": "Wrong format", "D": "Low memory"}, "correct": "A"},
    {"id": "da_20", "question": "In Pandas, what does df.describe() NOT show?", "options": {"A": "Mean", "B": "Standard deviation", "C": "Unique values", "D": "Quartiles"}, "correct": "C"},
    {"id": "da_21", "question": "You need to rank sales by region in SQL. Which function is appropriate?", "options": {"A": "ORDER BY ONLY", "B": "RANK() OVER", "C": "SUM()", "D": "DISTINCT()"}, "correct": "B"},
    {"id": "da_22", "question": "In Power BI, slicers are primarily used to:", "options": {"A": "Format visuals", "B": "Filter data interactively", "C": "Create measures", "D": "Export data"}, "correct": "B"},
    {"id": "da_23", "question": "Which concept describes combining multiple datasets into one view?", "options": {"A": "Parsing", "B": "Filtering", "C": "Data integration", "D": "Encryption"}, "correct": "C"},
    {"id": "da_24", "question": "In a relational database, a foreign key:", "options": {"A": "Ensures row uniqueness", "B": "Creates data redundancy", "C": "Links one table to another", "D": "Generates indexes"}, "correct": "C"},
    {"id": "da_25", "question": "Which Excel feature helps remove duplicate rows?", "options": {"A": "Text-to-columns", "B": "Remove Duplicates", "C": "Flash Fill", "D": "Goal Seek"}, "correct": "B"},
    {"id": "da_26", "question": "What type of join returns all rows from the left table and matching rows from the right?", "options": {"A": "INNER JOIN", "B": "RIGHT JOIN", "C": "FULL JOIN", "D": "LEFT JOIN"}, "correct": "D"},
    {"id": "da_27", "question": "Which Pandas function combines rows of dataframes vertically?", "options": {"A": "merge()", "B": "concat()", "C": "join()", "D": "stack()"}, "correct": "B"},
    {"id": "da_28", "question": "A KPI card on a dashboard should contain:", "options": {"A": "Many numbers", "B": "One main metric", "C": "Detailed explanations", "D": "Small text"}, "correct": "B"},
    {"id": "da_29", "question": "Correlation values close to 0 indicate:", "options": {"A": "Strong relationship", "B": "Weak relationship", "C": "Negative relationship", "D": "Perfect relationship"}, "correct": "B"},
    {"id": "da_30", "question": "Which SQL query returns only unique combinations of two columns?", "options": {"A": "SELECT col1, col2", "B": "SELECT UNIQUE col1, col2", "C": "SELECT DISTINCT col1, col2", "D": "SELECT COUNT(col1, col2)"}, "correct": "C"},
    {"id": "da_31", "question": "What is the primary purpose of pivot_table() in Pandas?", "options": {"A": "Filtering rows", "B": "Aggregating data", "C": "Visualizing plots", "D": "Parsing dates"}, "correct": "B"},
    {"id": "da_32", "question": "In data cleaning, inconsistent date formats should be:", "options": {"A": "Ignored", "B": "Converted to a single standard format", "C": "Deleted", "D": "Split into year and month only"}, "correct": "B"},
    {"id": "da_33", "question": "In SQL, the opposite of UNION is:", "options": {"A": "EXCEPT", "B": "JOIN", "C": "WHERE", "D": "HAVING"}, "correct": "A"},
    {"id": "da_34", "question": "Which file format is BEST for storing large, structured datasets?", "options": {"A": "TXT", "B": "CSV", "C": "PARQUET", "D": "DOCX"}, "correct": "C"},
    {"id": "da_35", "question": "Which visualization is best for showing a trend over time?", "options": {"A": "Histogram", "B": "Area chart", "C": "Pie chart", "D": "Scatter plot"}, "correct": "B"},
    {"id": "da_36", "question": "Pandas groupby() is best used for:", "options": {"A": "Splitting and summarizing data", "B": "Adding new columns", "C": "Sorting values", "D": "Merging datasets"}, "correct": "A"},
    {"id": "da_37", "question": "Which SQL keyword is used to alias a column name?", "options": {"A": "RENAME", "B": "ALIAS", "C": "AS", "D": "LET"}, "correct": "C"},
    {"id": "da_38", "question": "What is the purpose of a data dictionary?", "options": {"A": "Store login credentials", "B": "Document fields, definitions, and data types", "C": "Visualize dashboards", "D": "Remove anomalies"}, "correct": "B"},
    {"id": "da_39", "question": "The best chart for comparing proportions across categories is:", "options": {"A": "Line chart", "B": "Pie chart", "C": "Bar chart", "D": "Donut chart"}, "correct": "C"},
    {"id": "da_40", "question": "A dataset has 1000 entries but 400 duplicate customer emails. What should you do?", "options": {"A": "Delete all emails", "B": "Deduplicate using unique email IDs", "C": "Replace duplicates with NULL", "D": "Keep duplicates"}, "correct": "B"}
]

MASTER_ANSWER_KEY = {q["id"]: q["correct"] for q in CYBER_QUESTIONS + DATA_QUESTIONS}

# ==============================================================================
#                             ENDPOINTS
# ==============================================================================

@app.get("/api")
def health_check():
    return {"status": "Active", "message": "Exam System Online"}

@app.get("/api/get-questions")
def get_questions(track: str = Query(..., description="Track: 'cybersecurity' or 'data_analyst'")):
    """
    Returns exactly 20 random questions from the selected track.
    """
    
    if track == "cybersecurity":
        source_bank = CYBER_QUESTIONS
    elif track == "data_analyst":
        source_bank = DATA_QUESTIONS
    else:
        raise HTTPException(status_code=400, detail="Invalid track.")

    # Shuffle and Pick 20
    # random.sample ensures no duplicates are picked
    shuffled = random.sample(source_bank, EXAM_SIZE)

    safe_questions = []
    for q in shuffled:
        safe_questions.append({
            "id": q["id"],
            "question": q["question"],
            "options": q["options"]
        })

    return safe_questions


@app.post("/api/submit-exam")
async def submit_exam(data: ExamSubmission):
    try:
        score = 0
        
        # Grade the exam
        for q_id, user_answer in data.answers.items():
            if q_id in MASTER_ANSWER_KEY:
                if MASTER_ANSWER_KEY[q_id] == user_answer:
                    score += 1

        # CALCULATE PERCENTAGE
        # Strictly divide by 20 (EXAM_SIZE), regardless of how many they answered.
        # This prevents answering 1 question correctly and getting 100%.
        percentage = (score / EXAM_SIZE) * 100
        
        passed_exam = percentage >= 50

        record = {
            "user_info": data.user_details.dict(),
            "track": data.user_details.selected_track,
            "exam_results": {
                "score": score,
                "total_questions_served": EXAM_SIZE,
                "percentage": percentage,
                "passed": passed_exam,
                "answers_submitted": data.answers
            },
            "submitted_at": datetime.utcnow()
        }

        await collection.insert_one(record)

        return {
            "message": "Submission Successful",
            "candidate": data.user_details.full_name,
            "track": data.user_details.selected_track,
            "score": score,
            "total": EXAM_SIZE,
            "percentage": percentage,
            "passed": passed_exam
        }

    except Exception as e:
        print(f"Server Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))