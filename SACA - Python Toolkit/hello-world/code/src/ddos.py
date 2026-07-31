from time import sleep
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from scapy.all import IP, UDP, TCP, Raw, send
import scapy.sendrecv
# IP  => maakt IP-pakket aan (netwerklaag)
# UDP => maakt UDP-segment aan (transportlaag)
# TCP => maakt TCP-segment aan (transportlaag)
# Raw => voegt data toe aan het pakket (payload)
# send => maakt het pakket aan en verstuurt het naar de bestemming

# Voorbeeld:
# custom_pkt = IP(dst="192.168.1.1")/TCP(dport=80, flags="S")/Raw(b"GET / HTTP/1.1\r\n\r\n")
# send(custom_pkt)  # Verstuurt een TCP SYN-pakket met HTTP-request als payload


def setup_driver():
    driver = webdriver.Firefox()
    url = "http://localhost:5001"  # URL van de Flask server
    driver.get(url)
    return driver

def update_log(driver, message): #<-- deze functie gemaakt met hulp van AI
    # Update de log-box in de browser
    try:
        driver.execute_script(f"""
                          const log = document.getElementById('packet-log');
                          log.innerHTML += `{message}<br>`;
                          log.scrollTop = log.scrollHeight; // Scroll naar beneden
                        """)
    except Exception as e:
        print(f"Error updating log: {e}")

def validate_choices(target, port, packets, driver):
    try:
        # Strict IP validation regex
        ip_regex = r"^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$"
        # Strict domain validation regex
        domain_regex = r"^([a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$"
    
        # Check if it's either a valid IP OR a valid domain
        if not (re.fullmatch(ip_regex, target) or re.fullmatch(domain_regex, target)):
            update_log(driver, "Invalid target IP address or domain.")
            return False
        
        # Check of de poort een geldig getal is
        if not (1 <= port <= 65535): # <== AI generated range (ik wist de range niet)
            update_log(driver, "Port number must be between 1 and 65535.")
            return False
        
        # Limiet het aantal pakketten tot 1000
        if not (1 <= packets <= 1000): 
            update_log(driver, "Number of packets must be between 1 and 1000.")
            return False
        
        return True
    
    except Exception as e:
        update_log(driver, f"Error validating choices: {e}")
        return False
    
def wait_for_form_submission(driver):
    try:
        # Wait for the form submission flag to become True
        WebDriverWait(driver, 60).until(
            lambda d: d.execute_script("return window.formSubmitted === true;")
        )
        return True
    except Exception as e:
        print(f"Error waiting for form submission: {e}")
        return False    

def get_choices(driver):
    try:
        target = driver.find_element(By.ID, "target").get_attribute("value")
        port = int(driver.find_element(By.ID, "port").get_attribute("value"))
        packets = int(driver.find_element(By.ID, "packets").get_attribute("value"))
        protocol = driver.find_element(By.ID, "protocol").get_attribute("value").upper()
        
        return target, port, packets, protocol
    
    except Exception as e:
        print(f"Error retrieving choices: {e}")
        return None, None, None, None
    
def create_packet(target, port, protocol):
    ip_layer = IP(dst=target)
    data = Raw(load="Testing :3")  # Payload data, kan aangepast worden
    
    if protocol == "UDP":
        return ip_layer / UDP(dport=port) / data
    elif protocol == "TCP":
        return ip_layer / TCP(dport=port, flags="S") / data
    else:
        print("Unsupported protocol. Use 'TCP' or 'UDP'.")
        return None
    
def send_packets(packet, count, driver):
    try:
        for i in range(count):
            scapy.sendrecv.send(packet)
            print(f"Packet {i+1}/{count} sent.")
            update_log(driver, f"Packet {i+1}/{count} sent.")
            sleep(0.5)
        
        update_log(driver, "Attack completed succesfully.")
    except Exception as e:
        update_log(driver, f"Error sending packets: {e}")
    finally:
        sleep(3)
        driver.quit()

        
def main():
    driver = setup_driver()
    update_log(driver, "Please fill in the form and click 'Start Attack' to begin.")
    
    if not wait_for_form_submission(driver):
        update_log(driver, "Form submission timed out.")
        sleep(3)
        driver.quit()
        return
    
    target, port, packets, protocol = get_choices(driver)
    
    if target and port and packets and protocol:
        if validate_choices(target, port, packets, driver):
            if not protocol in ["TCP", "UDP"]:
                update_log(driver, "Invalid protocol. Please choose 'TCP' or 'UDP'.")
                sleep(3)
                driver.quit()
                return
            
            packet = create_packet(target, port, protocol)
            if packet:
                update_log(driver, f"Sending {packets} {protocol} packets to {target}:{port}...")
                send_packets(packet, packets, driver)
            else:
                update_log(driver, "Failed to create packet.")
                sleep(3)
                driver.quit()
        else:
            sleep(3)
            driver.quit()
    else:
        update_log(driver, "Missing or invalid input. Please try again.")
        sleep(3)
        driver.quit()
    
if __name__ == "__main__":
    main()