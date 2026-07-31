from src import random_pw_gen_and_vault as pwg
import string
import base64
from pathlib import Path

# Test config
TEST_VAULT = Path("test_vault.txt")


def main():
    test_password_gen()
    test_password_strength()
    test_password_encoding()
    test_vault_functionality()
    
def test_password_gen():
    pwd = pwg.generate_password()
    assert len(pwd) == 20
    
    for length in [7, 8, 12, 18, 20, 21, 34]:
        pwd = pwg.generate_password(length)
        assert len(pwd) == length
        
    pwd = pwg.generate_password(length)
    assert any(c in string.ascii_lowercase for c in pwd)
    assert any(c in string.ascii_uppercase for c in pwd)
    assert any(c in string.digits for c in pwd)
    assert any(c in string.punctuation for c in pwd)
    
def test_password_strength():
    # Strong passwords
    assert pwg.is_strong_password("StrongP@SS1!") is True
    assert pwg.is_strong_password("A1b@cD2#") is True
    assert pwg.is_strong_password("P@ssw0rd123!") is True
    assert pwg.is_strong_password("1234!abcdEFGH") is True
    
    # Weak passwords
    assert pwg.is_strong_password("weakpassword") is False
    assert pwg.is_strong_password("Short1") is False
    assert pwg.is_strong_password("12345678") is False
    assert pwg.is_strong_password("abcdefgh") is False
    assert pwg.is_strong_password("!@#$%^&*") is False
    assert pwg.is_strong_password("") is False
    
    #Edge cases
    assert pwg.is_strong_password("ALLUPPER123!") is False # No lowercase
    assert pwg.is_strong_password("alllower123!") is False # No uppercase
    assert pwg.is_strong_password("NoNumbers@") is False # No digits
    assert pwg.is_strong_password("NoSpecial1") is False # No special characters

    
def test_password_encoding():
    test_cases = [
        ("test123", "dGVzdDEyMw=="),
        ("password@123", "cGFzc3dvcmRAMTIz"),
        ("!@#$%^&*()", "IUAjJCVeJiooKQ=="),
        ("", ""),  # Empty string
    ]
    
    for password, expected in test_cases:
        encoded = pwg.encode_password(password)
        assert encoded == expected
        
        # Verify decoding
        assert base64.b64decode(encoded.encode()).decode() == password
    
def test_vault_functionality():
    service = "test_service"
    password = "test_password"
    original_vault = Path("C:\\Users\\abdul\\testfolder\\vault.txt")
    
    try:
        # Test saving password
        pwg.save_password(service, password)
        assert original_vault.exists()
        
        with open(original_vault, "r") as f:
            content = f.read()
        assert f"{service}: {password}\n" in content
    # Finally is optional if you want to get rid of the vault after the test, if you wish to keep your vault (if you're actually gonna use it) comment this out    
    finally:
        # Clean up
        if original_vault.exists():
            original_vault.unlink()
        