from pathlib import Path
from send2trash import send2trash
import shutil

# Maakt lijst van alle bestanden van een directory (evnetueel filtering op extensie)
def list_files(directory):
    
    # Genereert een lijst van alle bestanden in een directory en subdirectories.
    return [f for f in Path(directory).rglob('*') if f.is_file()]  # Zoek recursief naar alle reguliere bestanden in de directory.

# Verwijdert bestanden door ze naar de prullenbak te verplaatsen
def remove_files(file_path):
    try:
        send2trash(str(file_path))
        print(f"Sent to trash: {file_path}")
    except Exception as e:
        print(f"Error deleting: {file_path}. \nError: {e}")
        
# Archiveert (maakt zip bestand) van een volledig map
def archive_folder(source_dir, archive_name):
    """
    source_dir -> pad naar waar je hem wilt archiveren
    archive_name -> naam van het zip bestand (zonder .zip)
    """ 
    try:
        shutil.make_archive(archive_name, 'zip', source_dir)
        print(f"Archive succesfully created: {archive_name}.zip")
    except Exception as e:
        print(f"Error archiving: {source_dir}. \nError: {e}")
        
def main():
    print("\n=== Automated Cleanup Tool ===\n")
    # Directory waar je bestanden wilt verwijderen
    directory = input("Enter the directory to clean up: ").strip()
    if not Path(directory).exists():
        print(f"Directory does not exist")
        return
    
    """
    Als je geen extensies opgeeft, krijg je alle bestanden in de directory
    Als je wel extensies opgeeft, krijg je alleen bestanden met die extensies
    """
    extension_filter = input("Do you wish to filter by file extension? (y/n): ").strip().lower()
    if extension_filter == 'y':
        extension = input("Enter the file extension (e.g., .txt, .log, .tmp): ").strip()
        files = [f for f in list_files(directory) if f.suffix == extension]
    else:
        files = list_files(directory)
        
    if not files:
        print("No files found.")
        return
    
    print("Found files:")
    for file in files:
        print(file)
        
    confirm = input("Do you want to send these files to the trash? (y/n): ").strip().lower()   
    if confirm == 'y':
        for file in files:
            remove_files(file)
    
    archive_choice = input("Do you want to archive it instead? (y/n): ").strip().lower() 
    if archive_choice == 'y':
        archive_name = input("Enter the name for the archive (without .zip): ").strip()
        archive_folder(directory, archive_name)

if __name__ == "__main__":
    main()