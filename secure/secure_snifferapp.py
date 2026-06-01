from flask import Flask, request, session, redirect, url_for
from flask_wtf import FlaskForm
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from wtforms import StringField, PasswordField
from wtforms.validators import DataRequired
from werkzeug.security import generate_password_hash, check_password_hash
from markupsafe import escape
import os

# ─── App Setup ────────────────────────────────────────────────
app = Flask(__name__)

# SECRET KEY — required for sessions and CSRF protection
# In production, load this from an environment variable, never hardcode it
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', os.urandom(24))

# ─── Security Extensions ──────────────────────────────────────

# CSRF Protection — prevents cross-site request forgery attacks
csrf = CSRFProtect(app)

# Rate Limiter — prevents brute force attacks
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["200 per day", "50 per hour"]
)

# ─── Simulated User Database ──────────────────────────────────
# In a real app this would be a proper database (e.g. PostgreSQL)
# Passwords are HASHED — never stored as plain text
USERS = {
    "admin": generate_password_hash("SecurePassword123!"),
    "emmanuel": generate_password_hash("MyPassword456!")
}

# ─── Login Form with CSRF Token ───────────────────────────────
class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])

# ─── Routes ───────────────────────────────────────────────────
@app.route("/")
def hello_world():
    form = LoginForm()
    content = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="UTF-8">
      <title>Free WiFi</title>
      <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@300;400&family=Jost:wght@300;400;500&display=swap" rel="stylesheet">
      <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@tabler/icons-webfont@latest/tabler-icons.min.css">
      <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
          min-height: 100vh;
          background: linear-gradient(160deg, #1a1208, #2c1f0e, #1a1208);
          display: flex; align-items: center; justify-content: center;
          font-family: 'Jost', sans-serif;
        }}
        .card {{
          background: rgba(255,255,255,0.04);
          border: 0.5px solid rgba(201,168,76,0.3);
          border-radius: 2px;
          padding: 2.5rem 2rem;
          width: 360px;
          position: relative;
        }}
        .card::before {{ content: '✦'; position: absolute; top: 10px; left: 12px; color: #c9a84c; font-size: 10px; opacity: 0.6; }}
        .card::after  {{ content: '✦'; position: absolute; bottom: 10px; right: 12px; color: #c9a84c; font-size: 10px; opacity: 0.6; }}
        h1 {{ font-family: 'Cormorant Garamond', serif; font-size: 26px; font-weight: 300; color: #f0e0b0; text-align: center; letter-spacing: 0.12em; }}
        .sub {{ font-size: 9px; font-weight: 500; letter-spacing: 0.35em; color: #c9a84c; text-align: center; text-transform: uppercase; margin: 4px 0 1.8rem; }}
        .divider {{ display: flex; align-items: center; justify-content: center; margin-bottom: 1.8rem; }}
        .gold-line {{ width: 40px; height: 1px; background: #c9a84c; margin: 0 12px; }}
        label {{ display: block; font-size: 10px; font-weight: 500; letter-spacing: 0.25em; text-transform: uppercase; color: #c9a84c; margin-bottom: 6px; }}
        .field {{ position: relative; margin-bottom: 1.2rem; }}
        .field i {{ position: absolute; left: 12px; top: 50%; transform: translateY(-50%); font-size: 15px; color: rgba(201,168,76,0.5); }}
        input {{
          width: 100%; background: rgba(255,255,255,0.05); border: 0.5px solid rgba(201,168,76,0.25);
          border-radius: 1px; color: #f0e0b0; font-family: 'Jost', sans-serif; font-size: 14px;
          padding: 10px 12px 10px 38px; outline: none;
        }}
        input::placeholder {{ color: rgba(240,224,176,0.3); }}
        input:focus {{ border-color: rgba(201,168,76,0.7); }}
        button {{
          width: 100%; background: transparent; border: 0.5px solid #c9a84c; color: #c9a84c;
          font-family: 'Jost', sans-serif; font-size: 11px; font-weight: 500;
          letter-spacing: 0.3em; text-transform: uppercase; padding: 12px;
          border-radius: 1px; cursor: pointer; margin-top: 0.5rem;
        }}
        button:hover {{ background: rgba(201,168,76,0.12); }}
        .footer {{ font-size: 10px; color: rgba(240,224,176,0.3); text-align: center; margin-top: 1.5rem; }}
        .error {{ color: #ff6b6b; font-size: 12px; text-align: center; margin-bottom: 1rem; }}
      </style>
    </head>
    <body>
      <div class="card">
        <h1>Free Wifi</h1>
        <p class="sub">Complimentary Wi-Fi Access</p>
        <div class="divider">
          <span class="gold-line"></span>
          <i class="ti ti-wifi" style="color:#c9a84c; font-size:14px;"></i>
          <span class="gold-line"></span>
        </div>

        {'<p class="error">Invalid username or password.</p>' if request.args.get('error') else ''}

        <form action="/login" method="post">

          <!-- FIX 3: CSRF Token — hidden field prevents cross-site forgery -->
          {form.hidden_tag()}

          <div class="field">
            <label for="username">Username</label>
            <i class="ti ti-user"></i>
            <input type="text" id="username" name="username"
                   placeholder="Enter your username"
                   autocomplete="off" maxlength="50">
          </div>
          <div class="field">
            <label for="password">Password</label>
            <i class="ti ti-lock"></i>
            <input type="password" id="password" name="password"
                   placeholder="Enter your password"
                   maxlength="100">
          </div>
          <button type="submit">Connect to Network</button>
        </form>
        <p class="footer">By connecting, you agree to our terms of service</p>
      </div>
    </body>
    </html>
    """
    return content


@app.route("/login", methods=["POST"])
@limiter.limit("5 per minute")  # FIX 7: Rate limiting — max 5 attempts per minute
def login():
    form = LoginForm()

    # FIX 3: CSRF validation happens automatically via flask-wtf
    if form.validate_on_submit():
        # FIX 1: Input is retrieved safely via WTForms
        username = form.username.data.strip()
        password = form.password.data

        # FIX 5: Actual authentication logic — check username exists and password matches
        if username in USERS and check_password_hash(USERS[username], password):
            # FIX 4: Password is checked against HASH — never compared as plain text
            session['user'] = username  # Store in secure server-side session
            # FIX 1: escape() prevents XSS — user input is sanitized before rendering
            return f"<p>Successfully connected as <b>{escape(username)}</b></p>"
        else:
            # Generic error message — never reveal whether username or password was wrong
            return redirect(url_for('hello_world', error=1))

    # CSRF validation failed
    return "Request validation failed.", 400


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('hello_world'))


# ─── Error Handlers ───────────────────────────────────────────
@app.errorhandler(429)
def rate_limit_exceeded(e):
    return "<p style='color:red;'>Too many login attempts. Please wait a minute and try again.</p>", 429

@app.errorhandler(400)
def bad_request(e):
    return "<p style='color:red;'>Bad request.</p>", 400


# ─── Run ──────────────────────────────────────────────────────
if __name__ == '__main__':
    # FIX 6: host="127.0.0.1" binds to localhost only — not exposed to all interfaces
    # FIX 2: ssl_context='adhoc' enables HTTPS — credentials are now encrypted
    # NOTE: For production use a real SSL certificate (e.g. Let's Encrypt)
    # and a proper WSGI server like gunicorn instead of app.run()
    app.run(host="127.0.0.1", port=5000, ssl_context='adhoc', debug=False)