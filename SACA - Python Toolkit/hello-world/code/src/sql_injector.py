import requests
import subprocess

def parse_url(url):
    if '?' in url:
        base_url, param_str = url.split('?', 1)
        parameters = param_str.split('&')
    else:
        base_url = url
        parameters = []
    return base_url, parameters

def run_sqlmap(url):
    # Gets sqlmap
    sqlmap_path = "C:\\Users\\abdul\\sqlmap-master\\sqlmap-master\\sqlmap.py"
    
    try:
        print(f"\nRunning sqlmap on {url}...")
        result = subprocess.run(
            ["py", sqlmap_path, "-u", url, "--batch", "--level=1"],
            capture_output=True, 
            text=True
        )
        
        if result.stdout:
            print("\nSQLMap Output:")
            print(result.stdout)
        else:
            print("\nNo output from SQLMap.")
        
        if result.stderr:
            print("\nSQLMap Errors:")
            print(result.stderr)
            
    except FileNotFoundError:
        print("sqlmap.py not found. Please check the provided path.")
    
    except Exception as e:
        print(f"An error occurred while running sqlmap: {e}")
        
def main():
    print("\n=== SQL Injection Tester ===\n")
    url = input("Enter the URL to test (e.g., http://example.com/page.php?id=1): ").strip()
    
    try:
        response = requests.get(url)
        if response.status_code != 200:
            print(f"Error: Server returned status code {response.status_code}.")
    except Exception as e:
        print(f"Error: Unable to connect to the server. {e}")
        return
    
    base_url, parameters = parse_url(url)
    
    print(f"\nParsed URL:\n- Base URL: {base_url}\n- Parameters: {parameters}")
    
    confirm = input("Do you want to run sqlmap on this URL? (y/n): ").strip().lower()
    if confirm == 'y':
        run_sqlmap(url)
    else:
        print("Exiting without running sqlmap.")

if __name__ == "__main__":
    main()
    
# Test URL: http://testphp.vulnweb.com/artists.php?artist=1