from src import brute_force_atk

# Om de tests te laten slagen, de flask server laten draaien en de SSH server laten draaien

def test_wordlist_exists(tmp_path):
    # Tijdelijke wordlist aanmaken
    wordlist = tmp_path / "wordlist.txt"
    wordlist.write_text("password123\nletmein\n123456\nadmin\nkali")
    
    with open(wordlist, 'r') as file:
        lines = file.readlines()
        assert lines == ["password123\n", "letmein\n", "123456\n", "admin\n", "kali"]
        
def test_login_attempt():
    username = "admin"
    password = "letmein"
    url = "http://localhost:6000/login"  # URL van de fake HTTP server
    
    assert brute_force_atk.attempt_login(username, password, url)
        
def test_http_brute_force():
    username = "admin"
    password_list = ["letmein", "123456", "admin"]
    url = "http://localhost:6000/login"  # URL van de fake HTTP server
    
    result = brute_force_atk.http_brute_force(username, password_list, url)

    assert result is not None  # Controleer of er een resultaat is, wat betekent dat er een succesvolle login is gevonden
    assert result[0] == username  # Controleer of de username correct is
    assert result[1] in password_list  # Controleer of het gevonden wachtwoord in de wachtwoordenlijst staat
        
        
def test_ssh_brute_force(capsys):
    username = "kali"
    password_list = ["letmein", "admin", "kali"]
    host = "192.168.216.140"  # ip van de kali VM -> vervangen door de ip adres die je wilt gebruiken
    port = 22

    brute_force_atk.ssh_brute_force(username, password_list, host, port)
    
    captured = capsys.readouterr()
    assert "Found valid SSH credentials" in captured.out  # Controleer of er een succesvolle login is gevonden
    assert username in captured.out  # Controleer of de username correct is
    assert any(pwd in captured.out for pwd in password_list)  # Controleer of het gevonden wachtwoord in de wachtwoordenlijst staat
    
def test_no_valid_credentials():
    username = "admin"
    password_list = ["wrongpassword", "letmeinwrong", "123456wrong"]
    url = "http://localhost:5000/login"  # URL van de fake HTTP server
    
    result = brute_force_atk.http_brute_force(username, password_list, url)
    
    assert result is None  # Controleer of er geen resultaat is, wat betekent dat er geen succesvolle login is gevonden
        
def test_brute_force():
    username = "admin"
    password_list = ["letmein", "123456", "admin", "kali"]
    url = "http://localhost:6000/login"  # URL van de fake HTTP server
    method = "http"
    host = "192.168.216.140" # ip van de kali VM -> vervangen door de ip adres die je wilt gebruiken
    
    if method == "http":
        result = brute_force_atk.brute_force(username, password_list, url, None, method)
        assert result is not None
        
    elif method == "ssh":
        result = brute_force_atk.brute_force(username, password_list, None, host, method)
        assert result is True  # Controleer of de SSH brute force functie succesvol is uitgevoerd
    else:
        assert False