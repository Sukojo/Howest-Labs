from src import hash_cracker
import hashlib

def test_crack_hash_found(tmp_path):
    # Tijdelijke wordlist aanmaken
    wordlist = tmp_path / "wordlist.txt"
    wordlist.write_text("password123\nletmein\n123456\nadmin\n")
    
    # Hash van het wachtwoord 'letmein' maken
    target_word = "letmein"
    target_hash = hashlib.sha256(target_word.encode()).hexdigest()
    
    # Testen als 'letmein' in de wordlist staat
    result = hash_cracker.crack_hash(target_hash, wordlist)
    assert result == "letmein"
    
def test_crack_hash_not_found(tmp_path):
    # Tijdelijke wordlist aanmaken
    wordlist = tmp_path / "wordlist.txt"
    wordlist.write_text("password123\n123456\nadmin\n")
    
    # Hash van een niet-bestaand wachtwoord maken
    target_word = "imsupercool"
    target_hash = hashlib.sha256(target_word.encode()).hexdigest()
    
    # Testen als 'imsupercool' niet in de wordlist staat
    result = hash_cracker.crack_hash(target_hash, wordlist) 
    assert result == None
    # kan ook zo => assert result is None
                # ^^ deze gebruikt in pw_gen_vault_test.py