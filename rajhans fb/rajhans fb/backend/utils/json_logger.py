import json
import os

BACKUP_DIR = "assets/json_backup"
os.makedirs(BACKUP_DIR, exist_ok=True)

def save_to_json(collection_name: str, document: dict):
    filename = f"{collection_name}.json"
    path = os.path.join(BACKUP_DIR, filename)
    data = []
    if os.path.exists(path):
        with open(path, "r") as f:
            try:
                data = json.load(f)
            except:
                data = []
    data.append(document)
    with open(path, "w") as f:
        json.dump(data, f, indent=4)
