import sys
from time import sleep
from scapy.all import IP, UDP, TCP, Raw
import scapy.sendrecv
from selenium.webdriver.common.by import By

from src.ddos import (
    validate_choices,
    create_packet,
    update_log,
    get_choices,
    send_packets
)

# Mock classes for testing
class MockDriver:
    def __init__(self):
        self.scripts = []
        self.elements = {
            "target": MockElement("192.168.1.1"),
            "port": MockElement("80"),
            "packets": MockElement("10"),
            "protocol": MockElement("TCP")
        }
    
    def execute_script(self, script):
        self.scripts.append(script)
    
    def find_element(self, by, value):
        return self.elements.get(value)
    
    def quit(self):
        self.scripts.append("Driver quit called")

class MockElement:
    def __init__(self, value):
        self.value = value
    
    def get_attribute(self, attr):
        return self.value

def test_validate_choices():
    driver = MockDriver()
    
    assert validate_choices("192.168.1.1", 80, 10, driver) is True
    assert validate_choices("example.com", 443, 1, driver) is True
    assert validate_choices("8.8.8.8", 53, 1000, driver) is True
    
    assert validate_choices("256.300.1.1", 80, 10, driver) is False
    assert validate_choices("example.com", 0, 1, driver) is False
    assert validate_choices("8.8.8.8", 53, 0, driver) is False
    assert validate_choices("8.8.8.8", 53, 1001, driver) is False
    

def test_create_packet():
    tcp_packet = create_packet("192.168.1.1", 80, "TCP")
    assert tcp_packet.haslayer(IP), "TCP packet should have IP layer"
    assert tcp_packet.haslayer(TCP), "TCP packet should have TCP layer"
    assert tcp_packet[TCP].dport == 80, "TCP port should be 80"
    assert tcp_packet[TCP].flags == "S", "TCP flags should be SYN"
    
    udp_packet = create_packet("192.168.1.1", 53, "UDP")
    assert udp_packet.haslayer(IP), "UDP packet should have IP layer"
    assert udp_packet.haslayer(UDP), "UDP packet should have UDP layer"
    assert udp_packet[UDP].dport == 53, "UDP port should be 53"
    

def test_update_log():
    driver = MockDriver()
    test_message = "Test log message"
    
    update_log(driver, test_message)
    
    assert len(driver.scripts) == 1, "Should execute one script"
    assert test_message in driver.scripts[0], "Script should contain message"
    

def test_get_choices():
    driver = MockDriver()
    
    target, port, packets, protocol = get_choices(driver)
    
    assert target == "192.168.1.1", "Target should match mock"
    assert port == 80, "Port should be 80"
    assert packets == 10, "Packet count should be 10"
    assert protocol == "TCP", "Protocol should be TCP"
    

def test_send_packets():
    driver = MockDriver()
    test_packet = IP(dst="192.168.1.1")/TCP(dport=80)

    original_send = scapy.sendrecv.send
    sent_packets = []
    
    def mock_send(pkt, *args, **kwargs):
        sent_packets.append(pkt)
        return len(pkt)
    
    try:
        scapy.sendrecv.send = mock_send
        send_packets(test_packet, 3, driver)
        
        assert len(sent_packets) == 3, "Should send 3 packets"
        assert len(driver.scripts) == 5, "Should log 3 packets + completion"
        
        for i in range(3):
            assert f"Packet {i+1}/3 sent" in driver.scripts[i], "Missing packet log"
        
        assert "Attack completed" in driver.scripts[3], "Missing completion message"
        
    finally:
        scapy.sendrecv.send = original_send
        
def test_edge_cases():
    driver = MockDriver()
    
    # Test minimum valid values
    assert validate_choices("0.0.0.0", 1, 1, driver) is True
    
    # Test maximum valid values
    assert validate_choices("255.255.255.255", 65535, 1000, driver) is True
    
    # Test invalid domain
    assert validate_choices("-invalid-.com", 80, 10, driver) is False

def run_tests():
    test_validate_choices()
    test_create_packet()
    test_update_log()
    test_get_choices()
    test_send_packets()
    test_edge_cases()

if __name__ == "__main__":
    run_tests()