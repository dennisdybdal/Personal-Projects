# Personal Projects

Dennis' hjemmeprojekter og andre private projekter. Bos 3D-print-projekter ligger i repoet `bo-projekter` - ikke her.

## Sådan arbejder vi
- Skriv til Dennis på dansk. Kort med substans. Brug "-" i stedet for tankestreg.
- Hvert projekt har sin egen mappe: `projekter/<kort-navn>/` med `NOTES.md` (mål, beslutninger, åbne spørgsmål), byggescript og outputs.
- Læs projektets `NOTES.md`, før du ændrer noget. Opdatér den, når en beslutning er truffet.
- Én ændring ad gangen, render igen, vis det nye billede.

## 3D-modeller (Blender uden skærm)
- Kør først `bash blender/setup.sh` (installerer Blenders Python-modul).
- 1 Blender-enhed = 1 meter (rum og møbler, ikke printmål).
- Kør `python3 projekter/<navn>/model.py`. Det skriver `model.blend` og billeder i `billeder/`. CPU-render tager et par minutter.
- Mål står øverst i scriptet eller i `NOTES.md`. En ændring er et nyt tal, ikke en ny model.
- Se selv billederne med Read-værktøjet, før du viser dem.

## Gem
- Commit med korte beskeder på almindeligt dansk ("Lerbordet flyttet tættere på vinduet"). Push til main.
- Ingen fotos af personer, ingen videoer, ingen filer over 20 MB. Renderbilleder er fine.
- Repoet er privat: der ligger mål og billeder fra hjemmet.

## Andre værktøjer
- Higgsfield (video/billeder) koster kreditter. Spørg Dennis, før noget genereres.
