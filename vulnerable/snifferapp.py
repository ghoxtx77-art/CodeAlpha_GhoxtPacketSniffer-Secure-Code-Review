from flask import Flask, request

app = Flask(__name__)

@app.route("/")
def hello_world():
    content = """
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="UTF-8">
      <title>Free WiFi</title>
      <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@300;400&family=Jost:wght@300;400;500&display=swap" rel="stylesheet">
      <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@tabler/icons-webfont@latest/tabler-icons.min.css">
      <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
          min-height: 100vh;
          background: linear-gradient(160deg, #1a1208, #2c1f0e, #1a1208);
          display: flex; align-items: center; justify-content: center;
          font-family: 'Jost', sans-serif;
        }
        .card {
          background: rgba(255,255,255,0.04);
          border: 0.5px solid rgba(201,168,76,0.3);
          border-radius: 2px;
          padding: 2.5rem 2rem;
          width: 360px;
          position: relative;
        }
        .card::before { content: '✦'; position: absolute; top: 10px; left: 12px; color: #c9a84c; font-size: 10px; opacity: 0.6; }
        .card::after  { content: '✦'; position: absolute; bottom: 10px; right: 12px; color: #c9a84c; font-size: 10px; opacity: 0.6; }
        h1 { font-family: 'Cormorant Garamond', serif; font-size: 26px; font-weight: 300; color: #f0e0b0; text-align: center; letter-spacing: 0.12em; }
        .sub { font-size: 9px; font-weight: 500; letter-spacing: 0.35em; color: #c9a84c; text-align: center; text-transform: uppercase; margin: 4px 0 1.8rem; }
        .divider { display: flex; align-items: center; justify-content: center; margin-bottom: 1.8rem; }
        .gold-line { width: 40px; height: 1px; background: #c9a84c; margin: 0 12px; }
        label { display: block; font-size: 10px; font-weight: 500; letter-spacing: 0.25em; text-transform: uppercase; color: #c9a84c; margin-bottom: 6px; }
        .field { position: relative; margin-bottom: 1.2rem; }
        .field i { position: absolute; left: 12px; top: 50%; transform: translateY(-50%); font-size: 15px; color: rgba(201,168,76,0.5); }
        input {
          width: 100%; background: rgba(255,255,255,0.05); border: 0.5px solid rgba(201,168,76,0.25);
          border-radius: 1px; color: #f0e0b0; font-family: 'Jost', sans-serif; font-size: 14px;
          padding: 10px 12px 10px 38px; outline: none;
        }
        input::placeholder { color: rgba(240,224,176,0.3); }
        input:focus { border-color: rgba(201,168,76,0.7); }
        button {
          width: 100%; background: transparent; border: 0.5px solid #c9a84c; color: #c9a84c;
          font-family: 'Jost', sans-serif; font-size: 11px; font-weight: 500;
          letter-spacing: 0.3em; text-transform: uppercase; padding: 12px;
          border-radius: 1px; cursor: pointer; margin-top: 0.5rem;
        }
        button:hover { background: rgba(201,168,76,0.12); }
        .footer { font-size: 10px; color: rgba(240,224,176,0.3); text-align: center; margin-top: 1.5rem; }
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
        <form action="/login" method="post">
          <div class="field">
            <label for="username">Username</label>
            <i class="ti ti-user"></i>
            <input type="text" id="username" name="username" placeholder="Enter your username">
          </div>
          <div class="field">
            <label for="password">Password</label>
            <i class="ti ti-lock"></i>
            <input type="password" id="password" name="password" placeholder="Enter your password">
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
def login():
    user = request.form.get("username")
    return f"Successfully logged in as <b>{user}</b>"

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=80)