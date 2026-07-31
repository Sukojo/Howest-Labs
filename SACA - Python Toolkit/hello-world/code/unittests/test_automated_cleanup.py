from pathlib import Path
from src import auto_cleanup

# tmp_path zorgt automatisch voor een tijdelijke directory die na de test wordt verwijderd. (veiliger voor te testen)

def test_list_files(tmp_path):
    """
    Test de list_files functie:
    - Maakt een tijdelijke directory en bestanden
    - Checkt of list_files() de juiste bestanden vindt
    """

    # 1. Maak een tijdelijke directory aan
    temp_dir = tmp_path / "tempdir"
    temp_dir.mkdir()

    # 2. Maak tijdelijke bestanden in deze directory
    file1 = temp_dir / "file1.txt"
    file2 = temp_dir / "file2.log"
    file1.write_text("inhoud bestand 1")
    file2.write_text("inhoud bestand 2")

    # 3. Roep onze functie aan
    found_files = auto_cleanup.list_files(temp_dir)

    # 4. Controleren of beide bestanden correct gevonden zijn
    assert file1 in found_files
    assert file2 in found_files

def test_remove_files(tmp_path):
    """
    Test de remove_files functie:
    - Maakt een tijdelijk bestand aan
    - Roept remove_files() erop aan
    - Checkt of bestand niet meer aanwezig is
    """

    # 1. Maak tijdelijke directory en bestand
    temp_dir = tmp_path / "tempdir"
    temp_dir.mkdir()
    
    temp_file = temp_dir / "testfile.txt"
    temp_file.write_text("inhoud testbestand")

    # 2. Verwijder bestand via onze functie
    auto_cleanup.remove_files(temp_file)

    # 3. Controleer dat het bestand niet meer bestaat op originele plaats
    # (Let op: send2trash stuurt naar prullenbak, maar in test kijken we alleen naar originele locatie)
    assert not temp_file.exists()
