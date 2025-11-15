# data.py (optional)
import json, os
DB_FILE = "database.json"

def load_db():
    if not os.path.exists(DB_FILE):
        with open(DB_FILE,"w") as f:
            json.dump({"users":{}, "teams":{}}, f)
    return json.load(open(DB_FILE))

def save_db(db):
    json.dump(db, open(DB_FILE,"w"), indent=4)

