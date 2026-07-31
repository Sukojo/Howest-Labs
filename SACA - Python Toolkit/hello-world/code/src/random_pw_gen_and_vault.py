import random
import base64
import re
import os
import string
from pathlib import Path

# Lengte van je wachtwoord kiezen
def generate_password(length=20):
    chars = (string.ascii_letters + string.digits + string.punctuation)
    pwd = ''.join(random.choice(chars) for _ in range (length))
    return pwd

def is_strong_password(password):
    pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*(),.?":{}|<>]).{8,}$'
    return bool(re.match(pattern, password))
    
    # (?=.*[a-z]) → at least one lowercase
    # (?=.*[A-Z]) → at least one uppercase
    # (?=.*\d) → at least one digit
    # (?=.*[!@#$%^&*(),.?":{}|<>]) → at least one special char
    # .{8,} → minimum length 8 characters
   
def encode_password(password):
    # Base64 encoding
    return base64.b64encode(password.encode()).decode()

def save_password(service_name, password):
    # Wachtwoord naar een bepaalde locatie opslaan
    vault_path = Path("C:\\Users\\abdul\\testfolder") # Plaats waar je vault wilt opslaan
    if not os.path.exists(vault_path):
        os.makedirs(vault_path) # Maak de map aan als deze niet bestaat
    vault_location = vault_path / "vault.txt" # Naam van je vault
    
    with open(vault_location, "a") as f:
        f.write(f"{service_name}: {password}\n")
    
    print(f"Password saved to {vault_location}")

def main():
    print("\n=== Random Password Generator and Vault ===\n")
    # User kiest lengte van het wachtwoord
    try:
        length = int(input("Enter the desired password length (default is 20): ").strip())
    except ValueError:
        print("Invalid input. Using default length of 20.")
        length = 20  
        
    # Wachtwoord genereren
    pwd = generate_password(length)
    print(f"Generated password: {pwd}")
    
    # Wachtwoord sterke controleren
    while not is_strong_password(pwd):
        print("Password is weak.")
            
        regenerate = input("Would you like to regenerate the password? (y/n): ").strip().lower()
        
        if regenerate != 'y':
            print("Using the previously generated password.")
            
        try:
            new_length = int(input("Enter the new password length (default is 20): ").strip())
        except ValueError:
            print("Invalid input. Using default length of 20.")
            new_length = 20 
                    
        pwd = generate_password(new_length)
        print(f"New generated password: {pwd}")
                
    print("Password is strong.")

    # Vragen of de gebruiker base64 encoding wilt gebruiken
    choice = input("Would you like to use base64 encoding? (y/n): ").strip().lower()
    if choice == 'y':
        # Base64 encoding
        encoded_password = encode_password(pwd)
        print(f"Base64 encoded password: {encoded_password}")
        pwd = encoded_password
    else:
        print("No base64 encoding applied.")
        print(f"Your password is: {pwd}")
    
    # Vragen voor service naam die bij wachtwoord behoort
    service_name = input("Enter the service name: ").strip()
    if not service_name:
        print("Service name cannot be empty.")
    else:
        save_password(service_name, pwd)

if __name__ == "__main__":
    main()


"""
Betere versie voor wachtwoord generatie omdat random niet even secure is en geraden kan worden:

import secrets
import string

length = 20
chars = (string.ascii_letters + string.digits + string.punctuation)
pwd = ''.join(secrets.choice(chars) for _ in range (length))

print(f"Password: {pwd}")
"""