# **Sukojo's Cybersecurity Toolkit**
*A guide as to how to utilize this toolkit and an explanation of its features, made for the SACA Project (CS@Howest, 2nd semester)*

---
### ⚠️ **Note on Testing**
If you run `pytest` to verify functionality, you may encounter **3 failed tests** related to the **Brute Force Login tool**.

This is expected behavior unless the required environment is properly set up.

To resolve this:
1. ✅ **Start the Flask server** used for the brute force login.
2. 🛠️ **Update the IP address** in `test_brute_force_atk.py` to match your own target machine or VM.

---

## **🛡️ Features 🛠️**

|   Tool                            |   Description                                                                                                                            |
|-----------------------------------|------------------------------------------------------------------------------------------------------------------------------------------|
| **Random Password Gen & Vault**   |   Generates a random password with an optional base64 encryption and saves it securely to your system                                    |
| **Automated Cleanup Tool**        |   Prompts you to select a folder path where files can be sent to the trash or archived based on your choice                              |
| **Hash Cracker**                  |   Allows you to select a hash to crack, provides an option to choose between SHA256 or MD5, and requires a wordlist path to crack hashes |
| **DDoS Attack Tool**              |   Launches a Selenium browser that acts as a GUI for sending up to 1000 packets in a simulated DDoS attack (with an attack overview)     |
| **Login Brute Forcer**            |   Prompts for a username, wordlist path for usernames/passwords, and lets you choose between HTTP or SSH for brute-forcing               |
| **SQL Injection Tool**            |   Asks for a URL, provides extra details like the base URL and parameters, and runs sqlmap for SQL injection testing                     |
| **Vulnerability Scanner**         |   Scans websites for vulnerabilities using nmap and/or socket scans, detailed results explained further down                             |
| **Email Threat Analyser**         |   Analyzes email content by extracting links and executables, saving them into a JSON file for further examination                       |
| **Web Reconnaissance Tool**       |   Scans a provided URL for URLs, phone numbers, and emails, generating a detailed report for you to review                               |

---

## **Getting everything ready**
### ***Installation***
1. **Create a virtual environment:**\
Open your terminal and run:
```
py -m venv .venv
```
2. **Activate your virtual environment:**
```
.\.venv\Scripts\activate
```
3. **Install dependencies:**\
With the virtual environment activated, install the required dependencies:
```
pip install -r requirements.txt
```
Or if the first command fails, use:
```
py -m pip install -r requirements.txt
```
4. **Required apps:**
- For **SQL Injection Tool**: install sqlmap
- For **Vulnerability Scanner**: install nmap

### ***Adjustments***
Before running the toolkit, a few changes need to be made for proper execution:

#### **Modifications in the src folder**
1. **In `random_pw_gen_and_vault.py`:**
- Change the path in the line:
  ```python
  vault_path = Path("C:\\Users\\abdul\\testfolder")
  ```
  Update it to where you want to save your password vault.

2. **In `sql_injector.py`:**
- Modify the line:
  ```python
  sqlmap_path = "C:\\Users\\abdul\\Documents\\Howest\\1e jaar Cybersec\\Scripting and code analysis\\sqlmap-master\\sqlmap-master\\sqlmap.py"
  ```
  Set it to the path where you downloaded `sqlmap.py`. Ensure the file path ends with `sqlmap.py` for it to work.

## **How to use**
Once everything is set up, run the toolkit using the following commands (while still in your virtual env):
```
cd .\code\src\ 
py .\main.py
```
---

## 🏮 **Feature Explanations and How to Use Them**
### 1. **Random Password Generator and Vault**
- Generates a random password (default length: 20); you can customize the length if desired.
- If the password is considered weak, you're prompted to generate a new one.
- Optionally encodes the password in base64.
- Prompts you to enter the associated service name.
- Displays the save location based on your configured `vault_path`.

### 2. **Automated Cleanup Tool**
- Prompts for the folder path to clean.
- Optionally filters files by extension (e.g., `.txt`, `.log`, `.tmp`).
- Asks whether to send files to the recycling bin.
- Optionally archives files; if selected, you're prompted to name the archive.

### 3. **Hash Cracker**
- Prompts you to enter the hash you'd like to crack.  
- Asks for the path to the wordlist that will be used during the cracking process.  
- Lets you choose the hashing algorithm: **SHA-256** or **MD5**.  
- If the hash is successfully matched with an entry in the wordlist, the result is displayed along with the time it took to crack.

### 4. **DDoS Attack Tool**
- Launches a Selenium-driven web interface acting as a GUI.  
- The form requests input for the **target IP/domain**, **port**, **number of packets**, and the protocol (**TCP** or **UDP**).  
- Once the form is submitted, a summary is displayed showing how many packets were sent, where they were sent, and which protocol was used.

**⚠️ Note**: Be aware that using this tool to target unauthorized services is illegal. Always ensure that you have explicit permission before conducting any tests.

### 5. **Login Brute Forcer**
- Asks which **username** you want to use.  
- Prompts for the **path to a wordlist** containing potential passwords.  
- Lets you choose between **SSH** or **HTTP** as the attack method:  
  - If **HTTP** is selected, you're prompted to enter the **target URL**.  
  - If **SSH** is selected, you’ll be asked for the **target IP address**.  
- Displays a list of all attempted combinations.  
- If successful, a **"Valid credentials"** message will show the correct username and password pair.

### 6. **SQL Injection Tool**
- Prompts for a **target URL** to test for SQL injection.  
- Parses and displays the URL by separating the **base URL** and its **parameters** for clarity.  
- Asks if you want to proceed with running **sqlmap** on the provided URL:  
  - If **No**, the script exits.  
  - If **Yes**, it runs sqlmap and saves the **log output** to a designated folder on your system for review.

### 7. **Vulnerability Scanner**
- Offers three scan types:
  1. **Domain/IP Port Scan Only**
  2. **URL-Based Web Vulnerability Scan**
  3. **Comprehensive Scan** (both)

- For **Port Scanning**:
  - Prompts for a domain or IP.
  - Lets you choose between a **fast nmap scan** or a **manual socket scan**:
    - **nmap**: Runs a quick scan (`-T4 -F`) and shows the open ports and their states.
    - **Socket scan**: Manually scans a given port range (default 1–1024) using raw sockets.

- For **Web Vulnerability Scanning**:
  - Prompts for a **target URL**.
  - Checks for **missing HTTP security headers** (e.g., `X-Frame-Options`, `CSP`, `HSTS`, etc.).
  - Parses the HTML to detect and display any **forms** on the page.
  - Scans the page for **common error messages** or signs of poor input sanitization (e.g., SQL errors, login failures).

- All results are printed to the console for review.


### 8. **Email Threat Analysis Tool**
- Prompts for the **path to the email** file to analyze.
- Parses the email content to extract **URLs** for further inspection.
- Checks for **suspicious attachments** that may pose a threat.
- Generates a **JSON report** summarizing the findings, including the extracted URLs and any identified threats.
- Saves the report as a `.json` file for analysis.

### 9. **Web Reconnaissance Tool**
- Prompt for the target URL
- Asks for crawl depth: This determines how deep the tool should scan, from the main page to linked pages (higher depth means more pages are scanned).
- Lets you choose between JSON or Text format for saving the results.
- Scans the site and checks for vulnerabilities, including URLs, phone numbers, emails, and other public data.
- Saves the scan report in the selected format.

---

⚠️ **Legal Disclaimer**\
This toolkit is intended for use only in **authorized** and **controlled environments**.\
 It must **never** be used on systems, networks, or applications without **explicit permission** from the owner. Unauthorized use of this toolkit may violate laws and regulations, including but not limited to privacy, security, and computer misuse laws.\
 **Users are fully responsible for ensuring their actions comply with all applicable legal requirements.**\
 Always use this toolkit responsibly and ethically.

 📝 **Product**\
 Creator: Abdullah