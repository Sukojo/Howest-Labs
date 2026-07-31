# Install ModSecurity

### Install packages  
```bash
sudo apt update
sudo apt-get install git g++ apt-utils autoconf automake build-essential libcurl4-openssl-dev  libgeoip-dev liblmdb-dev libpcre2-dev libtool libxml2-dev libyajl-dev pkgconf zlib1g-dev
```
### Get & install ModSecurity  
1. Clone the repository from Github into the correct folder.  
```bash
sudo git clone --recursive https://github.com/owasp-modsecurity/ModSecurity /usr/local/src/ModSecurity
```
2. Build, auto configure & make ModSecurity  
```bash
cd /usr/local/src/ModSecurity/
sudo ./build.sh
sudo ./configure
sudo make -j$(nproc)
sudo make install
```

ModSecurity is now installed in the folder /usr/local/src/ModSecurity. Test with `ls /usr/local/modsecurity/lib/libmodsecurity.so` if the library is created.

---
### Get the NGINX plugin  
Create a new directory and get the plugin from the Github repository. Make sure to get the corresponding NGINX version.  

```bash
sudo mkdir /usr/local/src/cpg
cd /usr/local/src/cpg
sudo git clone https://github.com/SpiderLabs/ModSecurity-nginx  
sudo wget http://nginx.org/download/nginx-1.28.3.tar.gz
sudo tar -xvzf nginx-1.28.3.tar.gz
```
> nginx-1.28.3.tar.gz`

---
### Configure the NGINX plugin

```bash
cd nginx-1.28.2/
sudo ./configure --with-compat --with-openssl=/usr/include/openssl/ --add-dynamic-module=/usr/local/src/cpg/ModSecurity-nginx 
sudo make modules
sudo cp objs/ngx_http_modsecurity_module.so /etc/nginx/modules/ 
```
---
### Configure NGINX  
To make sure that NGINX is able to use the plugin the module needs to be loaded in the `nginx.conf`. Add `load_module modules/ngx_http_modsecurity_module.so;` to enable the modsecurity module. Do this on the top directives of the configuration.

```nginx
user  nginx;
worker_processes  auto;
...
load_module modules/ngx_http_modsecurity_module.so;
...
```
---

# Configure ModSecurity
`modsecurity.conf` is the primary configuration file for the ModSecurity web application firewall engine. It defines global settings for request/response inspection, logging, data handling, and transformations before loading rule files like OWASP CRS

1. Create and edit the configuration and change SecRuleEngine from `DetectionOnly` to `On`.  
```bash
sudo mkdir -p /etc/nginx/modsec
sudo cp /usr/local/src/ModSecurity/modsecurity.conf-recommended /etc/nginx/modsec/modsecurity.conf  
```

2. Enable ModSecurity's unicode.mapping configuration file that defines character mappings for Unicode normalization during transformations like t:urlDecodeUni. It helps prevent evasion attacks by converting Unicode sequences (e.g., multi-byte encodings of < or /) into their canonical ASCII equivalents based on a specified code page, ensuring consistent rule matching.  
```bash
sudo cp /usr/local/src/ModSecurity/unicode.mapping /etc/nginx/modsec/
```

3. Install & Enable the OWASP CRS 
```bash
sudo git clone https://github.com/coreruleset/coreruleset /opt/coreruleset
sudo mv /opt/coreruleset/crs-setup.conf.example /opt/coreruleset/crs-setup.conf
```

4. `REQUEST-900-EXCLUSION-RULES-BEFORE-CRS.conf` is a template configuration file in the OWASP CRS rules directory used for custom exclusions that run in phase 1 (request headers) before the main CRS rules are evaluated.
```bash
sudo mv /opt/coreruleset/rules/REQUEST-900-EXCLUSION-RULES-BEFORE-CRS.conf.example /opt/coreruleset/rules/REQUEST-900-EXCLUSION-RULES-BEFORE-CRS.conf
```

5. Create a new configuration file `/etc/nginx/modsec/main.conf`   And add the following lines to the config file.  
```nginx
Include /etc/nginx/modsec/modsecurity.conf
Include /opt/coreruleset/crs-setup.conf
Include /opt/coreruleset/rules/*.conf
```

Now ModSecurity is configured with the CRS rules.

---

## Setup in the Virtual host
To enable Mod Security in the Web Environment the configuration must be loaded in the NGINX configuration files.

For Nginx with ModSecurity (via ngx_http_modsecurity_module), the best practice is to load core configs (modsecurity.conf, crs-setup.conf) globally in the http block for efficiency and consistency, then override/enable per server (virtual host) block as needed for site-specific tuning.

Global in http Block (Recommended) `/etc/nginx/nginx.conf`

Place shared settings once at http level to avoid duplication across servers, reducing memory/performance overhead:


```
...
http {
...
    modsecurity on;
    modsecurity_rules_file /etc/nginx/modsec/main.conf;
...
```

Browse to the site and test with various payloads to see if Mod Security blocks them.

Example error log output:
```
2026/02/06 15:12:09 [error] 32386#32386: *1 [client 172.16.245.1] ModSecurity: Access denied with code 403 (phase 2). Matched "Operator `Ge' with parameter `5' against variable `TX:BLOCKING_INBOUND_ANOMALY_SCORE' (Value: `20' ) [file "/opt/coreruleset/rules/REQUEST-949-BLOCKING-EVALUATION.conf"] [line "222"] [id "949110"] [rev ""] [msg "Inbound Anomaly Score Exceeded (Total Score: 20)"] [data ""] [severity "0"] [ver "OWASP_CRS/4.24.0-dev"] [maturity "0"] [accuracy "0"] [tag "anomaly-evaluation"] [tag "OWASP_CRS"] [hostname "lab1http.websecurity"] [uri "/index.php"] [unique_id "177039072935.772068"] [ref ""], client: 172.16.245.1, server: lab1http.websecurity, request: "GET /index.php?%3Cscript%3Ealert(1)%3C/script%3E HTTP/1.1", host: "lab1http.websecurity"
```

Example Modsecurity log: `/var/log/modsec_audit.log`

```
ModSecurity: Warning. Matched "Operator `Rx' with parameter `(?i)\b(?:eval|set(?:timeout|interval)|new[\s\x0b]+Function|a(?:lert|tob)|btoa|(?:promp|impor)t|con(?:firm|sole\.(?:log|dir))|fetch)[\s\x0b]*[\(\{]' against variable `ARGS_NAMES:<script>alert(1)</script>' (Value: `<script>alert(1)</script>' ) [file "/opt/coreruleset/rules/REQUEST-941-APPLICATION-ATTACK-XSS.conf"] [line "775"] [id "941390"] [rev ""] [msg "Javascript method detected"] [data "Matched Data: alert( found within ARGS_NAMES:<script>alert(1)</script>: <script>alert(1)</script>"] [severity "2"] [ver "OWASP_CRS/4.24.0-dev"] [maturity "0"] [accuracy "0"] [tag "application-multi"] [tag "language-multi"] [tag "platform-nodejs"] [tag "attack-xss"] [tag "xss-perf-disable"] [tag "paranoia-level/1"] [tag "OWASP_CRS"] [tag "OWASP_CRS/ATTACK-XSS"] [tag "capec/1000/152/242"] [hostname "lab1http.websecurity"] [uri "/index.php"] [unique_id "177039072935.772068"] [ref "o8,6v15,25t:htmlEntityDecode,t:jsDecode"]
ModSecurity: Access denied with code 403 (phase 2). Matched "Operator `Ge' with parameter `5' against variable `TX:BLOCKING_INBOUND_ANOMALY_SCORE' (Value: `20' ) [file "/opt/coreruleset/rules/REQUEST-949-BLOCKING-EVALUATION.conf"] [line "222"] [id "949110"] [rev ""] [msg "Inbound Anomaly Score Exceeded (Total Score: 20)"] [data ""] [severity "0"] [ver "OWASP_CRS/4.24.0-dev"] [maturity "0"] [accuracy "0"] [tag "anomaly-evaluation"] [tag "OWASP_CRS"] [hostname "lab1http.websecurity"] [uri "/index.php"] [unique_id "177039072935.772068"] [ref ""]
```


 
---

# ModSecurity WAF tuning for low-resources

Edit `/etc/nginx/modsec/modsecurity.conf`
## Key changes:


### Response body inspection disabled:

```nginx
# Default = SecResponseBodyAccess On
SecResponseBodyAccess Off
```

Response body inspection was disabled to reduce memory usage and CPU overhead.

For this honeypot, inspecting outgoing server responses is less important than detecting incoming malicious traffic.



### Reduced request body limits: 

```nginx
# Default = SecRequestBodyLimit 13107200
SecRequestBodyLimit 1048576
# Default = SecRequestBodyNoFilesLimit 131072
SecRequestBodyNoFilesLimit 65536
# Default = SecArgumentsLimit 1000
SecArgumentsLimit 200
```

These limits reduce the amount of data ModSecurity buffers and parses.

- `SecRequestBodyLimit 1048576` limits request bodies to 1 MB.
- `SecRequestBodyNoFilesLimit 65536` limits non-file POST data to 64 KB.
- `SecArgumentsLimit 200` limits the number of request parameters.

This helps protect the honeypot from oversized payloads and parameter-flooding attempts.

**Updated argument limit rule :**
```nginx
SecRule &ARGS "@ge 200" \"id:'200007', phase:2,t:none,log,deny,status:400,msg:'Failed to fully parse request body due to large argument count',severity:2"
```

> The blocking rule was updated to match the new `SecArgumentsLimit` value.

### Reduced audit log size:

```nginx
SecAuditEngine RelevantOnly  
# Default = SecAuditLogParts ABIJDEFHZ
SecAuditLogParts ABHZ
```

Audit logging is limited to relevant transactions only.

The log parts were reduced from the full audit log format to `ABHZ`, which keeps useful request and rule details while avoiding large request and response body dumps.

That keeps request headers and rule details, but avoids bodies.