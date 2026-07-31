# 04/03

**Assignment:** Secure Web Environment

**Confirmed:**
- Access to Elastic
![alt text](Images/elastic-dashboard.png)
- Nginx is availabe
![alt text](Images/nginx-welcome.png)

---

## Steps taken

1. Altered the index.html for a more structured look
2. Added security measures as seen in lab3

---

### 1 - Structuring index.html

Altered html from
```html
<!DOCTYPE html>
<html>
<head>
<title>Group 14</title>
<h1>Welcome to group 14 honeypot site!</h1>
<ul>
        <ul>Muhammet AKKUS</ul>
        <ul>Moustafa ALHAJ ABDO</ul>
        <ul>Zeini Ddin FATAYRJI</ul>
        <ul>Abdullah SHAFAQUET</ul>
</ul>
</body>
</html>
```

to

```html
<!DOCTYPE html>
<html>
<head>
    <title>Group 14</title>
</head>
<body>
    <h1>Welcome to group 14's site!</h1>
    <ul>
        <li>Muhammet AKKUS</li>
        <li>Moustafa ALHAJ ABDO</li>
        <li>Zeini Ddin FATAYRJI</li>
        <li>Abdullah SHAFAQUET</li>
    </ul>
</body>
</html>
```

### 2 - Secure /etc/nginx/conf.d/default.conf as seen in lab3

First make a static folder under: `/usr/share/nginx/html`
- `sudo mkdir -p /usr/share/nginx/html/static
- `/usr/share/nginx/html/static`

Then we'll secure the current `default.conf` file by adding:
- Security Headers
- Cache Control
- Hide nginx version 

```nginx
server {
    listen 80;
    server_name group14.hp.edu.technet.howest.be;

    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    listen [::]:443 ssl;
    http2 on;


    listen 443 quic reuseport;
    listen [::]:443 quic reuseport;
    http3 on;

    server_name group14.hp.edu.technet.howest.be;

    root /usr/share/nginx/html;
    index index.html index.htm index.php;

    ssl_certificate     /etc/ssl/certs/group14.crt;
    ssl_certificate_key /etc/ssl/private/nginx.key;
    ssl_protocols       TLSv1.2 TLSv1.3;
    ssl_prefer_server_ciphers off;

    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;
    ssl_session_tickets on;
    ssl_session_ticket_key /etc/nginx/ssl/session.key;
    ssl_early_data on;


    add_header Alt-Svc 'h3=":443"; ma=86400';

    # Hide nginx version
    server_tokens off;

    # ==== Security Headers ====
    # 1. Prevent MIME sniffing
    add_header X-Content-Type-Options "nosniff" always;

    # 2. Block clickjacking
    add_header X-Frame-Options "DENY" always;

    # 3. Protection against XSS injection
    add_header Content-Security-Policy "default-src 'self';" always;

    # ==== Cache Control ====
    # Static folder - best practice for static content
    location /static/ {
        etag on;
        expires 1y;
        add_header Cache-Control "public, immutable" always;
    }

    # All other locations - best practice for dynamic content
    location / {
        try_files $uri $uri/ =404;
    }

    location /nginx_status {
        stub_status on;
        allow 127.0.0.1;
        deny all;
    }

    location ~ \.php$ {
        fastcgi_pass unix:/run/php/php8.4-fpm.sock;
        fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
        include fastcgi_params;
    }
}
```