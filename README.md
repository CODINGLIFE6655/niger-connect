# Niger Connect

Application web construite avec FastAPI.

## Lancer en local

Depuis le dossier du projet, crée et active un environnement virtuel, puis installe les dépendances :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Démarre ensuite le serveur :

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Ouvre http://127.0.0.1:8000 dans ton navigateur. `--reload` redémarre le serveur quand le code change.

La base de données SQLite est créée localement au démarrage. Ne publie pas les fichiers de base de données ni les informations personnelles qu'ils peuvent contenir.
