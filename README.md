# AES slaptažodžių tvarkyklė

Tai yra informacijos saugumo dalyko užduotis – slaptažodžių tvarkyklės programa.

Programa leidžia vartotojui:
- užsiregistruoti;
- prisijungti;
- pridėti slaptažodžio įrašą;
- ieškoti įrašo pagal pavadinimą;
- atnaujinti slaptažodžio įrašą;
- ištrinti slaptažodžio įrašą;
- sugeneruoti atsitiktinį slaptažodį;
- parodyti slaptažodį tik vartotojui pareikalavus;
- nukopijuoti slaptažodį į iškarpinę.

## Naudotos technologijos

- Python
- Tkinter
- CSV failai
- cryptography biblioteka
- AES-GCM šifravimas
- PBKDF2 slaptažodžių maiša

## Kaip paleisti programą

1. Atsisiųsti projektą.
2. Įsidiegti reikalingas bibliotekas:

```bash
pip install -r requirements.txt