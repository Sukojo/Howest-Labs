## 1. Download the CA Certificate

1. First download the CA certificate (`hp_ca.crt`) from the link provided in the documentation.

```
https://ca.hp.edu.technet.howest.be/hp_ca.crt
```

2. Install it under trusted root certs store.
## 2. Generate a private key (Keep on the server)

```bash
sudo openssl genpkey -algorithm RSA -out /etc/ssl/private/nginx.key -pkeyopt rsa_keygen_bits:2048
```

## 3. Create a CSR with `nginx.key` using the provided `csr-san.cnf`:

1. edit the `csr-san.cnf`:
```c
[ req ]
default_bits = 2048
prompt = no
default_md = sha256
distinguished_name = req_distinguished_name
req_extensions = v3_req

[ req_distinguished_name ]
C = BE
ST = West-Flanders
L = Brugge
O = Howest
OU = CS
CN = group14.hp.edu.technet.howest.be

[ v3_req ]
keyUsage = critical, digitalSignature, keyEncipherment
extendedKeyUsage = serverAuth
subjectAltName = @alt_names

[ alt_names ]
DNS.1 = group14.hp.edu.technet.howest.be

```

2. Use our private key generated previously `nginx.key` and the `csr-san.cnf`
```bash
sudo openssl req -new \
  -key /etc/ssl/private/nginx.key \
  -out /etc/ssl/certs/group14.csr \
  -config csr-san.cnf
```


## 4. Upload the CSR to the CA server via SFTP, then download the signed `.crt`.

```bash
su luke
sftp group14@ca.hp.edu.technet.howest.be
put /etc/ssl/certs/group14.csr
ls
get group14.crt
exit
sudo mv group14.crt /etc/ssl/certs/group14.crt
```

## 5. Edit the Nginx Configuration:

```nginx
sudo nano /etc/nginx/conf.d/default.conf

# Put the following in the server { ... }

ssl_certificate     /etc/ssl/certs/group14.crt;
ssl_certificate_key /etc/ssl/private/nginx.key;
ssl_protocols       TLSv1.2 TLSv1.3;
ssl_prefer_server_ciphers off; 
```

Reload Nginx:
```bash
sudo systemctl reload nginx
```