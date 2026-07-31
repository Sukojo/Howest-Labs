import hashlib
from pathlib import Path
import time

def crack_hash(hash_to_crack, wordlist_path, algorithm='sha-256'):
    wordlist_path = Path(wordlist_path)
    
    if not wordlist_path.exists():
        print(f"Wordlist file {wordlist_path} does not exist.")
        return None
    
    with open(wordlist_path, 'r') as file:
        for word in file:
            word = word.strip() # Strip() zal de spaties en enters verwijderen
            hashed_word = hash_word(word, algorithm)
            if hashed_word == hash_to_crack:
                return word
    return None

def hash_word(word, algorithm='sha-256'):
    # Hash een woord met de opgegeven algoritme
    word_bytes = word.encode('utf-8')
    if algorithm =='sha-256':
        return hashlib.sha256(word_bytes).hexdigest()
    elif algorithm == 'md5':
        return hashlib.md5(word_bytes).hexdigest()
    else:
        raise ValueError(f"Unsupported algorithm: {algorithm}, only 'sha-256' and 'md5' are supported.")

def main():
    print("\n=== Hash Cracker ===\n")
    # Vraagt welke hash je wilt kraken
    hash_to_crack = input("Please enter the hash you want to crack: ").strip()
    wordlist_path = input("Please enter the path to the wordlist file (e.g. wordlist.txt): ").strip()
    algorithm = input("Please enter the hashing algorithm (sha-256 or md5): ").strip().lower()
    if not algorithm:
        algorithm = 'sha-256' # Default naar sha-256 als er geen algoritme is opgegeven
    
    try:
        # Start de timer
        start_time = time.time()
        print(f"Cracking hash {hash_to_crack} using {algorithm} algorithm...")
        # Voer de hash cracking uit
        password = crack_hash(hash_to_crack, wordlist_path, algorithm)
        # Stop de timer
        end_time = time.time()
        # Bereken de tijd die het heeft gekost om de hash te kraken
        elapsed_time = end_time - start_time
        
        if password:
            print(f"Password found: {password}")
        else:
            print("Password not found in the wordlist.")
        
        print(f"Time taken: {elapsed_time:.2f} seconds")
    except ValueError as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()