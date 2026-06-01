# Manual Security Code Review
## Application: Royal Hotel Free WiFi Login Page
## Language: Python (Flask)
## Reviewer: Emmanuel
## Date: 2026-05-21
## Task: CodeAlpha Cybersecurity Internship — Task 3

---

## 1. Review Methodology

This review was conducted using two methods:

- **Static Analysis** — Bandit (automated Python security linter)
- **Manual Inspection** — Line-by-line code review of the Flask application

The target application is a captive portal login page built with Python Flask, originally developed as part of Task 2 (Network Packet Sniffer). The app simulates a hotel free WiFi login page and runs on HTTP port 80.

---

## 2. Scope

| Item | Detail |
|---|---|
| File Audited | app.py |
| Language | Python 3 |
| Framework | Flask |
| Lines of Code | 88 |
| Tools Used | Bandit 1.9.4, Manual Review |

---

## 3. Static Analysis Results (Bandit)

**Command used:**
```
bandit -r app.py -f txt -o bandit_report.txt
```

**Findings:**

| ID | Issue | Severity | Confidence | Location |
|---|---|---|---|---|
| B104 | Hardcoded bind to all interfaces (0.0.0.0) | Medium | Medium | app.py line 92 |

**Total issues found by Bandit:** 1 Medium, 0 High, 0 Low

> Note: Bandit only detects code-level patterns. Logic flaws and design vulnerabilities require manual review.

---

## 4. Manual Review Findings

---

### VULN-001 — Cross-Site Scripting (XSS)

**Severity:** HIGH  
**Location:** `app.py` — `login()` function  
**CWE:** CWE-79

**Vulnerable Code:**
```python
user = request.form.get("username")
return f"Successfully logged in as <b>{user}</b>"
```

**Description:**  
User input is taken directly from the form and injected into the HTML response without any sanitization or escaping. An attacker can submit a malicious script as their username and it will execute in the victim's browser.

**Proof of Concept:**  
Enter the following as the username in the login form:
```
<script>alert('XSS')</script>
```
The script executes on the response page.

**Remediation:**
```python
from markupsafe import escape
return f"Successfully logged in as <b>{escape(user)}</b>"
```

---

### VULN-002 — Credentials Transmitted Over HTTP (No HTTPS)

**Severity:** CRITICAL  
**Location:** `app.py` line 92 — `app.run()`  
**CWE:** CWE-319

**Vulnerable Code:**
```python
app.run(host="0.0.0.0", port=80)
```

**Description:**  
The application runs over plain HTTP on port 80. All data transmitted between the client and server — including usernames and passwords — is sent as unencrypted plaintext. A network attacker using a packet sniffer can capture credentials in real time.

**Proof of Concept:**  
During Task 2, a packet sniffer was used to capture POST data from this exact application. The username and password were visible as plaintext in the captured packets.

**Remediation:**
```python
# Development
app.run(host="127.0.0.1", port=5000, ssl_context='adhoc')

# Production — use a real certificate
app.run(host="0.0.0.0", port=443, ssl_context=('cert.pem', 'key.pem'))
```

---

### VULN-003 — No CSRF Protection

**Severity:** HIGH  
**Location:** HTML login form  
**CWE:** CWE-352

**Vulnerable Code:**
```html
<form action="/login" method="post">
  <input type="text" name="username">
  <input type="password" name="password">
  <button type="submit">Connect</button>
</form>
```

**Description:**  
The login form contains no CSRF token. A malicious website can forge a POST request to `/login` on behalf of an authenticated user without their knowledge, tricking the server into accepting it as legitimate.

**Remediation:**
```python
from flask_wtf.csrf import CSRFProtect
csrf = CSRFProtect(app)
app.config['SECRET_KEY'] = 'strong-secret-key'
```
Add `{{ form.hidden_tag() }}` inside the HTML form to inject the CSRF token.

---

### VULN-004 — Passwords Not Hashed

**Severity:** CRITICAL  
**Location:** `app.py` — `login()` function  
**CWE:** CWE-256

**Vulnerable Code:**
```python
# No hashing at all — password handled as plain text
user = request.form.get("username")
```

**Description:**  
The application never hashes or securely stores passwords. In any real application, storing or transmitting plain text passwords means that a database breach immediately exposes every user's credentials.

**Remediation:**
```python
from werkzeug.security import generate_password_hash, check_password_hash

# Store hashed password
hashed = generate_password_hash("user_password")

# Verify on login
check_password_hash(hashed, input_password)  # returns True or False
```

---

### VULN-005 — No Authentication Logic

**Severity:** HIGH  
**Location:** `app.py` — `login()` function  
**CWE:** CWE-287

**Vulnerable Code:**
```python
@app.route("/login", methods=["POST"])
def login():
    user = request.form.get("username")
    return f"Successfully logged in as <b>{user}</b>"
```

**Description:**  
The login function never validates the submitted credentials against any stored user data. Any username and password combination is accepted, making authentication completely non-functional. The password field is completely ignored.

**Remediation:**
```python
if username in USERS and check_password_hash(USERS[username], password):
    session['user'] = username
    return redirect(url_for('dashboard'))
else:
    return redirect(url_for('hello_world', error=1))
```

---

### VULN-006 — Binding to All Network Interfaces

**Severity:** MEDIUM  
**Location:** `app.py` line 92  
**CWE:** CWE-605  
**Detected By:** Bandit (B104)

**Vulnerable Code:**
```python
app.run(host="0.0.0.0", port=80)
```

**Description:**  
Using `0.0.0.0` binds the application to every available network interface, making it reachable from external networks unintentionally. This unnecessarily expands the attack surface.

**Remediation:**
```python
# Development — bind to localhost only
app.run(host="127.0.0.1", port=5000)

# Production — use gunicorn with explicit interface
# gunicorn -w 4 -b 127.0.0.1:5000 app:app
```

---

### VULN-007 — No Rate Limiting on Login Endpoint

**Severity:** MEDIUM  
**Location:** `app.py` — `/login` route  
**CWE:** CWE-307

**Vulnerable Code:**
```python
@app.route("/login", methods=["POST"])
def login():
```

**Description:**  
There is no limit on the number of login attempts from a single IP address. An attacker can automate thousands of login requests per second to brute force credentials without any throttling or lockout mechanism.

**Remediation:**
```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(get_remote_address, app=app)

@app.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():
```

---

## 5. Vulnerability Summary

| ID | Vulnerability | Severity | CWE | Detection Method |
|---|---|---|---|---|
| VULN-001 | Cross-Site Scripting (XSS) | HIGH | CWE-79 | Manual |
| VULN-002 | No HTTPS / Plaintext Credentials | CRITICAL | CWE-319 | Manual |
| VULN-003 | No CSRF Protection | HIGH | CWE-352 | Manual |
| VULN-004 | Passwords Not Hashed | CRITICAL | CWE-256 | Manual |
| VULN-005 | No Authentication Logic | HIGH | CWE-287 | Manual |
| VULN-006 | Binding to All Interfaces | MEDIUM | CWE-605 | Bandit (B104) |
| VULN-007 | No Rate Limiting | MEDIUM | CWE-307 | Manual |

**Risk Distribution:**
- Critical: 2
- High: 3
- Medium: 2
- Low: 0

---

## 6. Secure Coding Best Practices

Based on the findings above, the following best practices are recommended for all future Flask development:

1. **Always use HTTPS** — Never accept credentials over plain HTTP
2. **Hash all passwords** — Use bcrypt or werkzeug's PBKDF2 implementation
3. **Sanitize all output** — Use `escape()` on any user-controlled data rendered in HTML
4. **Enable CSRF protection** — Use flask-wtf on every form
5. **Implement rate limiting** — Protect all authentication endpoints
6. **Use environment variables** — Never hardcode secrets or keys in source code
7. **Bind to localhost in development** — Never expose debug servers to all interfaces
8. **Use a production WSGI server** — Replace `app.run()` with gunicorn or uWSGI in production
9. **Return generic error messages** — Never reveal whether a username or password was wrong specifically
10. **Keep dependencies updated** — Regularly run `pip audit` to check for known vulnerabilities

---

## 7. Remediation Reference

All vulnerabilities above have been fixed in the secure version of the application located at:
```
secure/app.py
```

The secure version implements HTTPS, CSRF protection, password hashing, real authentication logic, input sanitization, rate limiting, and localhost-only binding.

---

*Review completed by Emmanuel — CodeAlpha Cybersecurity Internship, Task 3*
