import os
import django
from pathlib import Path
import sys

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.conf import settings
from films.models import Film

with open('debug_result.txt', 'w', encoding='utf-8') as f:
    f.write("\n=== DIAGNOSTIC MEDIA FILES ===\n")
    f.write(f"DEBUG: {settings.DEBUG}\n")
    f.write(f"BASE_DIR: {settings.BASE_DIR}\n")
    f.write(f"MEDIA_ROOT: {settings.MEDIA_ROOT}\n")
    f.write(f"MEDIA_URL: {settings.MEDIA_URL}\n")

    f.write("\n--- Listing Last 5 Films ---\n")
    films = Film.objects.all().order_by('-id')[:5]

    if not films:
        f.write("No films found.\n")
    else:
        for film in films:
            f.write(f"\nID: {film.id}\n")
            f.write(f"Titre: {film.titre}\n")
            f.write(f"Affiche Field Value: '{film.affiche}'\n")
            if film.affiche:
                try:
                    f.write(f"URL: {film.affiche.url}\n")
                    f.write(f"Path: {film.affiche.path}\n")
                    exists = os.path.exists(film.affiche.path)
                    f.write(f"File Exists on Disk? {exists}\n")
                except Exception as e:
                    f.write(f"Error accessing attributes: {e}\n")
            else:
                f.write("No affiche set.\n")

    f.write("\n=== END DIAGNOSTIC ===\n")
print("Done writing to debug_result.txt")
