# 🍎  Fruit & Vegetable Recognition system

## Folder Structure
```
fresh_fruits/
├── app.py                  ← Flask backend (routes: /, /predict, /get_details, /uploads)
├── create_database.py      ← Run ONCE to create fruits_vegetables.db
├── requirements.txt
├── uploads/                ← Uploaded images saved here (auto-created)
└── templates/
    └── index.html          ← Frontend UI (served by Flask)
```

## Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Create the database (run ONCE)
```bash
python create_database.py
```
This creates `fruits_vegetables.db` in the same folder.

### 3. Start the Flask server
```bash
python app.py
```

### 4. Open in browser
```
http://127.0.0.1:5000
```

## How it's connected

| Frontend action          | JS fetch call              | Flask route          | What it does                          |
|--------------------------|----------------------------|----------------------|---------------------------------------|
| Click Analyze button     | POST `/predict`            | `predict()`          | Runs ML model, returns prediction     |
| Click any fruit/veg card | GET `/get_details/<name>`  | `get_details()`      | Queries SQLite DB, returns info       |
| Click "See Full Details" | GET `/get_details/<name>`  | `get_details()`      | Same — opens detail page for result   |
| Page load                | (none — Flask serves HTML) | `index()`            | Serves `templates/index.html`         |
