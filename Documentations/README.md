# Overview of the Honeypot

## Cowrie (Telnet Honeypot — port 2223)

Cowrie is a medium-to-high interaction honeypot designed to log brute force attacks and shell interaction performed by an attacker. In our setup it runs on **Telnet port 2223**, to ensure it's kept off the standard ports.

When an attacker connects, Cowrie presents a fake interactive shell. All commands entered, credentials attempted, and files downloaded are logged to `/home/cowrie/cowrie/var/log/cowrie/cowrie.json`, which is picked up by Filebeat and forwarded to our ELK stack for analysis.

> **Demo:**
> Connect using:
> ```bash
> telnet group14.hp.edu.technet.howest.be 2223
> ```
> Credentials: username `root`, password empty.
>
> Once in the fake shell, try commands like `whoami`, `pwd`, `ls`, `uname -a`.
>
> In a second terminal, watch the logs populate in real time:
> ```bash
> sudo tail -f /home/cowrie/cowrie/var/log/cowrie/cowrie.json
> ```

SSH is disabled in our Cowrie config, Telnet is the sole exposed surface, which reduces resource usage while still capturing automated scanners and brute-force bots that probe non-standard ports.

## Integrated Web Honeypot (FastAPI — port 443)

The FastAPI web application itself acts as a second layer of honeypot. It exposes a route (`/admin` and related paths) that logs interaction attempts. Any access to admin functionality by unauthenticated or unauthorized users is captured in `honeypot.jsonl` and surfaced in the Kibana dashboard.

Nginx + ModSecurity (with the OWASP Core Rule Set) sits in front of FastAPI, logging and blocking common web attacks such as SQLi, XSS, and path traversal, with all events forwarded to the ELK stack via Filebeat.

> **Demo Honeypot:**
> ```bash
> curl -k https://group14.hp.edu.technet.howest.be/admin
> sudo tail -f /var/www/car-enthusiast/code/app/honeypot.jsonl
> ```
 
> **Demo SQLi (blocked by ModSecurity):**
> ```bash
> curl -k "https://group14.hp.edu.technet.howest.be/login?username=admin'--"
> sudo tail -f /var/log/modsec_audit.log
> ```
 
> **Demo XSS (escaped by Jinja2):**
>
> In any input field on the site, submit: `<script>alert('xss')</script>`
>
> It renders as escaped text, the script never executes.
 
> **Demo Rate limiting:**
> ```bash
> for i in {1..20}; do
>   curl -k -s -o /dev/null -w "%{http_code}\n" \
>     https://group14.hp.edu.technet.howest.be/login
> done
> ```
> Responses quickly shift from 200 to 404 once the limit kicks in.
 
> **Demo Blocked sensitive paths:**
> ```bash
> curl -k https://group14.hp.edu.technet.howest.be/.env
> curl -k https://group14.hp.edu.technet.howest.be/.git/config
> curl -k https://group14.hp.edu.technet.howest.be/honeypot.db
> ```
> All return 404.

# Overview of the secure environment

## Stack

| Layer | Technology |
| ----- | ---------- |
| Web server | Nginx (TLS 1.2/1.3, HTTP/2, QUIC/HTTP3) |
| WAF | ModSecurity + OWASP Core Rule Set |
| Application server | Gunicorn (UvicornWorker) |
| Web framework | FastAPI |
| Database | SQLite via SQLAlchemy ORM |
| Template engine | Jinja2 |

## Features

- **Registration & login** — cookie-based sessions signed with HMAC using `APP_SECRET_KEY`
- **User profile** — update user data and upload an avatar image
- **Avatar upload** — processed with Pillow: re-saved pixel-by-pixel at a capped resolution to strip any embedded code or metadata. Only pixel data survives.
- **Admin panel** (`/admin`) — overview of all users, enable/disable accounts
- **Honeypot route** — logs unauthorized admin access attempts to `honeypot.jsonl`

## Security measures

| Threat | Mitigation |
|---|---|
| SQL injection | SQLAlchemy ORM with parameterized queries — no raw SQL |
| XSS / HTML injection | Jinja2 auto-escaping on all templates |
| File upload code injection | Pillow pixel-strip re-save, enforced max size |
| Clickjacking | `X-Frame-Options: DENY` header |
| MIME sniffing | `X-Content-Type-Options: nosniff` header |
| Web attacks (SQLi, XSS, path traversal) | ModSecurity + OWASP CRS |
| Brute force / scanning | Nginx rate limiting (`limit_req_zone`, 5r/s burst 10) |
| Sensitive file exposure | Nginx blocks `/.`, `.env`, `.git`, `.sql`, `.db` etc. |
| Secret exposure | `.env` file outside web root, not committed to git |

## Project structure

```
/var/www/car-enthusiast/code/
├── app/
│   ├── main.py              # App entry point, route registration, debug mode
│   ├── database.py          # SQLite engine, session handling, safe get_db()
│   ├── dependencies.py      # Auth guards: get_current_user, get_current_admin
│   ├── auth.py              # Cookie creation and validation (HMAC)
│   ├── honeypot.jsonl       # Integrated honeypot access log (written here at runtime)
│   ├── models/
│   │   ├── user.py          # User table definition
│   │   └── cars.py          # Cars table definition
│   ├── routes/
│   │   ├── auth_routes.py   # /login, /register, /logout
│   │   ├── admin_routes.py  # /admin/* (admin-guarded)
│   │   ├── car_routes.py    # Car browsing (user-guarded)
│   │   ├── user_routes.py   # Profile, avatar upload (user-guarded)
│   │   └── honeypot_routes.py # Honeypot trap logging
│   └── templates/           # Jinja2 HTML + embedded CSS
│       ├── fake_admin.html  # Honeypot trap — served to unauthorized /admin visitors
│       ├── admin.html       # Real admin panel (admin-guarded)
│       └── ...              # login, register, profile, cars
├── static/
│   └── avatars/             # Uploaded and default avatar images
├── honeypot.db              # SQLite database
├── seed.py                  # Seeds initial data
└── .env                     # SECRET_KEY, DEBUG, DATABASE_URL (not in git)
```

# Overview of the dashboards

Our dashboard provides an overview of all incoming traffic to the honeypot and it consists of 6 panels:

![alt text](Images/dashboard.png)


1. **Requests over time**
    - A time-series line chart which shows the total number of HTTP requests hitting the server, grouped in 3 hour blocks. Set up to detect DDoS bursts, brute forcing attacks and automated scanning spikes. A sharp traffic peak immediately stands out, making it easy to spot at glace.
2. **Amount of requests per server**
    - A bar chart showing the total amount of requests per server.
3. **Response codes distribution**
    - A pie chart to show HTTP response codes across all logged requests, used to detect scanning/automated scanners (404) probing for common paths, admin panels, etc.
    - As well as picking up on backend failures (503) and brute force patterns.
4. **Top attacking IPs**
    - A bar chart showing the top 5 source IPs by request count, making it easier to detect who's attacking and cross-reference their activity with the "Requests over time" chart to reconstruct attack timelines.
5. **Top commands executed in cowrie**
    - A simple list showing the top 10 inputs entered into the cowrie shell. 
6. **User agents**
    - A bar chart of the top user agent strings seen across all requests. Browsers send versioned User-Agent strings *(Mozilla/5.0 (Windows NT 10.0; Win64; x64))*, automated tools typically don't. Seeing `curl`, Python
    `requests`, `gobuster`, `sqlmap`, an empty/missing agent, or a single UA string *(python-requests/2.28.1)* responsible for thousands of requests is a reliable indicator of scripted attacks rather than human browsing.


# Step-by-step guide to set up the honeypot

## Prerequisites
 
- Ubuntu 24 VM with root/sudo access
- Domain pointed at the server: `group14.hp.edu.technet.howest.be`
- SSL certificate at `/etc/ssl/certs/group14.crt` and key at `/etc/ssl/private/nginx.key`
- CA certificate for the Howest Elasticsearch instance: `elastic_http_ca.crt`


## Cowrie

> Full upstream documentation: https://docs.cowrie.org/en/latest/INSTALL.html

#### Step 1. Install system dependencies
***On Debian based systems***
```bash
sudo apt-get install git python3-pip python3-venv libssl-dev libffi-dev build-essential libpython3-dev python3-minimal authbind
```

#### Step 2: Create a user account
```bash
sudo adduser --disabled-password cowrie

sudo su - cowrie
```

#### Step 3: Checkout the code
```bash
git clone http://github.com/cowrie/cowrie

cd cowrie
```

#### Step 4: Setup virtual environment
```bash
pwd
python3 -m venv cowrie-env
```

#### Step 5: Configure Cowrie
Edit `/home/cowrie/cowrie/etc/cowrie.cfg`:
```ini
[honeypot]
# Shell backend — lightweight, no QEMU/KVM overhead
backend = shell

# Disable TTY session recording to reduce disk I/O
ttylog = false

[ssh]
# SSH disabled — Telnet is the exposed surface
enabled = false

[telnet]
# Telnet honeypot on port 2223
enabled = true
listen_endpoints = tcp:2223:interface=0.0.0.0
```

#### Step 6: Start Cowrie
```bash
source cowrie-env/bin/activate
cowrie start
```
#### Step 7: Port redirect to use telnet port
```bash
sudo iptables -t nat -A PREROUTING -p tcp --dport 22 -j REDIRECT --to-port 2222
```

#### Step 8: Add logrotate rule
 
Create `/etc/logrotate.d/cowrie`:
```
/home/cowrie/cowrie/var/log/cowrie/cowrie.json {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    copytruncate
    dateext
    dateformat -%Y%m%d
    size 50M
}
```
## FastAPI Web Application

#### Step 1: Install python dependencies
```bash
sudo apt-get install python3 python3-venv python3-pip
```

#### Step 2: Create application repository
```bash
sudo mkdir -p /var/www/car-enthusiast/code
sudo chown muhammet:www-data /var/www/car-enthusiast/code
```

#### Step 3: Clone the repository
```bash
cd /var/www/car-enthusiast/code
git clone <gitlab-repo-url> .
```

#### Step 4: Set up virtual environment
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

#### Step 5: Create the `.env` file
```bash
# /var/www/car-enthusiast/code/.env
DEBUG=false
APP_SECRET_KEY=<generate with: openssl rand -hex 32>
DATABASE_URL=sqlite:////var/www/car-enthusiast/code/honeypot.db
```

#### Step 6: Seed initial data
```bash
python seed.py
```

#### Step 7: Install and enable the systemd service
Create `/etc/systemd/system/car-enthusiast.service`:
```ini
[Unit]
Description=Gunicorn serving car-enthusiast
After=network.target
 
[Service]
User=muhammet
Group=www-data
WorkingDirectory=/var/www/car-enthusiast/code
Environment="PATH=/var/www/car-enthusiast/code/.venv/bin"
ExecStart=/var/www/car-enthusiast/code/.venv/bin/gunicorn \
    -w 2 -k uvicorn.workers.UvicornWorker \
    app.main:app --bind 127.0.0.1:8000
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/var/www/car-enthusiast/code
 
[Install]
WantedBy=multi-user.target
```
 
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now car-enthusiast
sudo systemctl status car-enthusiast
```

#### Step 8: Harden filesystem permissions (privilege escalation prevention)**
 
Lock down the venv so only root can modify it, prevent www-data from writing to the codebase, protect the database, and clear compiled Python cache:
 
```bash
# Venv owned by root, app can read and execute, not modify/write
sudo chown -R root:root /var/www/car-enthusiast/code/.venv
sudo chmod -R 755 /var/www/car-enthusiast/code/.venv
 
# Remove write access from www-data group across the entire codebase
sudo chmod -R g-w /var/www/car-enthusiast/code
 
# Web directory itself not writable by group or other
sudo chmod 755 /var/www/car-enthusiast
 
# Database only readable/writable by the owner
sudo chmod 600 /var/www/car-enthusiast/code/honeypot.db
 
# Remove compiled Python cache => no stale bytecode left on disk
find /var/www/car-enthusiast/code -name "__pycache__" -type d -exec rm -rf {} +
```
 


## Nginx + ModSecurity

> Full config available in the GitLab repository under `/etc/nginx/`.
 
#### Step 1: Install Nginx with ModSecurity
```bash
sudo apt-get install nginx libnginx-mod-http-modsecurity
```
 
#### Step 2: Install OWASP Core Rule Set
```bash
sudo git clone https://github.com/coreruleset/coreruleset /opt/coreruleset
sudo cp /opt/coreruleset/crs-setup.conf.example /opt/coreruleset/crs-setup.conf
```
 
#### Step 3: Configure ModSecurity
 
`/etc/nginx/modsec/main.conf`:
```nginx
Include /etc/nginx/modsec/modsecurity.conf
Include /opt/coreruleset/crs-setup.conf
Include /opt/coreruleset/rules/*.conf
```
 
Key settings in `/etc/nginx/modsec/modsecurity.conf`:
```nginx
SecRuleEngine On
SecRequestBodyAccess On
SecResponseBodyAccess On
SecAuditEngine RelevantOnly
SecAuditLog /var/log/modsec_audit.log
 
# Private dirs — never use /tmp
SecTmpDir /var/cache/modsecurity/tmp/
SecDataDir /var/cache/modsecurity/data/
```
 
```bash
sudo mkdir -p /var/cache/modsecurity/{tmp,data}
sudo chown -R nginx:nginx /var/cache/modsecurity/
sudo chmod 700 /var/cache/modsecurity/tmp /var/cache/modsecurity/data
```
 
#### Step 4: Test and enable Nginx
```bash
sudo nginx -t
sudo systemctl enable --now nginx
```

## Filebeat → Elasticsearch → Kibana
 
Filebeat collects Nginx logs and ships them directly to the Elasticsearch instance over HTTPS. Kibana then visualizes the data in the group-14 dashboard.
 
#### Step 1: Install Filebeat
```bash
sudo apt-get install filebeat
```
 
#### Step 2: Place the CA certificate
```bash
cp elastic_http_ca.crt /home/moustafa/elastic_http_ca.crt
```
 
#### Step 3: Configure `/etc/filebeat/filebeat.yml`
```yaml
filebeat.inputs:
  - type: filestream
    id: nginx-access
    enabled: true
    paths:
      - /var/log/nginx/access.log
    prospector.scanner.fingerprint.length: 64
    fields:
      service.name: nginx
      project: car-enthusiast-honeypot
      host_role: web-honeypot
      log_type: access
    fields_under_root: true
 
  - type: filestream
    id: nginx-error
    enabled: true
    paths:
      - /var/log/nginx/error.log
    prospector.scanner.fingerprint.length: 64
    fields:
      service.name: nginx
      project: car-enthusiast-honeypot
      host_role: web-honeypot
      log_type: error
    fields_under_root: true

  - type: filestream
    id: cowrie-json
    enabled: true
    paths:
      - /home/cowrie/cowrie/var/log/cowrie/cowrie.json
    fields:
      service.name: cowrie
      log_type: cowrie
    fields_under_root: true
 
filebeat.config.modules:
  path: ${path.config}/modules.d/*.yml
  reload.enabled: false
 
setup.ilm.enabled: false
 
setup.template.name: "group-14-filebeat"
setup.template.pattern: "group-14-filebeat*"
setup.template.settings:
  index.number_of_shards: 1
 
setup.kibana:
  host: "https://elastic.hp.edu.technet.howest.be:5601"
  username: "group-14"
  password: "<group-14-password>"
  ssl.certificate_authorities: ["/home/moustafa/elastic_http_ca.crt"]
 
output.elasticsearch:
  hosts: ["https://elastic.hp.edu.technet.howest.be:9200"]
  username: "group-14"
  password: "<group-14-password>"
  ssl.certificate_authorities: ["/home/moustafa/elastic_http_ca.crt"]
  ssl.verification_mode: certificate
  index: "group-14-filebeat"
  preset: balanced
 
processors:
  - add_host_metadata:
      when.not.contains.tags: forwarded
  - add_cloud_metadata: ~
  - add_docker_metadata: ~
  - add_kubernetes_metadata: ~
 
logging.level: info
```
 
#### Step 4: Enable the Nginx module
 
Without this, logs arrive as raw `message` strings. The module parses them into structured fields (`http.response.status_code`, `source.ip`, `user_agent.original`) that the dashboard panels depend on.
 
```bash
sudo filebeat modules enable nginx
```
 
Edit `/etc/filebeat/modules.d/nginx.yml`:
```yaml
- module: nginx
  access:
    enabled: true
    var.paths: ["/var/log/nginx/access.log", "/var/log/nginx/accessssl.log"]
  error:
    enabled: true
    var.paths: ["/var/log/nginx/error.log"]
  ingress_controller:
    enabled: false
```
 
#### Step 5: Push index template and start Filebeat
```bash
sudo filebeat setup --index-management
sudo systemctl enable --now filebeat
sudo systemctl status filebeat
```
 
#### Step 6: Create Kibana index pattern
 
In Kibana → Stack Management → Index Patterns, create `group-14-filebeat*`, then build the dashboard panels from [Section 3](#3-overview-of-the-dashboards) using fields `source.ip`, `http.response.status_code`, `user_agent.original`, and `host.name`.
