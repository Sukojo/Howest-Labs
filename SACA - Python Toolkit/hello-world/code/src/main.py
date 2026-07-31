import random_pw_gen_and_vault
import auto_cleanup
import hash_cracker
import brute_force_atk
import sql_injector
import vulnerability_scanner
import email_threat_analysis
import ddos
import web_recon


banner = r"""
   _____       __           _     
  / ___/__  __/ /______    (_)___ 
  \__ \/ / / / //_/ __ \  / / __ \
 ___/ / /_/ / ,< / /_/ / / / /_/ /
/____/\__,_/_/|_|\____/_/ /\____/ 
                     /___/        

"""

# while True: <-- dient ervoor zodat je niet telkens main() blijft aanroepen, zo voorkom je ook recursieproblemen
def main():
    while True:
        print(banner)
        print("\nWelcome to the toolkit, please have a look: ")
        print("--------------------------------------------------")
        print("1. Random password generator and vault")
        print("2. Automated cleanup tool")
        print("3. Hash cracker")
        print("4. DDoS attack tool") 
        print("5. Login brute force attack")
        print("6. SQL Injection tool")
        print("7. Vulnerability scanner")
        print("8. Email threat analysis tool") 
        print("9. Web reconnaissance tool") 
        print("0. Exit")
    
        choice = input("\nPlease choose which tool you'd like to use: ")
    
        if choice == '1':
            random_pw_gen_and_vault.main()
            input("Press Enter to continue...")
    
        elif choice == '2':
            auto_cleanup.main()
            input("Press Enter to continue...")
        
        elif choice == '3':
            hash_cracker.main()
            input("Press Enter to continue...")
        
        elif choice == '4':
            ddos.main()
            input("Press Enter to continue...")
        
        elif choice == '5':
            brute_force_atk.main()
            input("Press Enter to continue...")
        
        elif choice == '6':
            sql_injector.main()
            input("Press Enter to continue...")
        
        elif choice == '7':
            vulnerability_scanner.main()
            input("Press Enter to continue...")
            
        elif choice == '8':
            email_threat_analysis.main()
            input("Press Enter to continue...")
            
        elif choice == '9':
            web_recon.run_scanner_from_menu()
            input("Press Enter to continue...")
            
        elif choice == '0':
            print("Exiting the toolkit. Goodbye!")
            break
        
        else:
            print("Invalid choice. Please try again.")
            input("Press Enter to continue...")
        
if __name__ == "__main__":
    main()