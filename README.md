# Task Manager API

Aplicatie web pentru gestionarea task-urilor, construita cu FastAPI, SQLite si autentificare JWT. Proiectul include un API REST pentru operatii CRUD si o interfata statica servita din folderul `static`.

## Functionalitati

- Autentificare admin cu email si parola
- Generare token JWT pentru acces securizat la API
- Creare, citire, actualizare si stergere task-uri
- Marcare task ca finalizat/nefinalizat
- Persistenta datelor in SQLite
- Initializare automata baza de date si cont admin la pornire
- Interfata web statica disponibila la ruta `/`
- Documentatie interactiva FastAPI la `/docs`

## Structura proiectului

```text
task-manager/
|-- main.py              # Pornirea aplicatiei FastAPI, middleware, rute principale
|-- config.py            # Configurari din .env si cai proiect
|-- database.py          # Conexiune SQLite si initializare tabele
|-- dependencies.py      # Dependinte FastAPI, inclusiv adminul autentificat
|-- schemas.py           # Modele Pydantic pentru request/response
|-- security.py          # Hash parole, verificare parole, JWT si OAuth2
|-- services.py          # Functii reutilizabile pentru admin si task-uri
|-- routers/
|   |-- __init__.py
|   |-- auth.py          # Endpoint autentificare
|   `-- tasks.py         # Endpoint-uri CRUD pentru task-uri
|-- static/
|   `-- index.html       # Interfata web
|-- requirements.txt     # Dependinte Python
|-- .env                 # Variabile de configurare locale
`-- task_manager.db      # Baza de date SQLite generata local
```

## Cum functioneaza CRUD-ul

CRUD-ul este disponibil pentru resursa `tasks`. Toate endpoint-urile pentru task-uri necesita autentificare cu token JWT.

1. Adminul se autentifica prin `POST /auth/login`, folosind emailul si parola configurate in `.env`.
2. Serverul verifica parola cu hash-ul salvat in tabela `admins`.
3. Daca autentificarea reuseste, API-ul returneaza un `access_token`.
4. Tokenul se trimite la cererile urmatoare in header:

```http
Authorization: Bearer TOKENUL_TAU
```

Operatiile CRUD:

- Create: `POST /tasks` creeaza un task nou pentru adminul autentificat.
- Read: `GET /tasks` listeaza task-urile adminului, iar `GET /tasks/{task_id}` returneaza un task specific.
- Update: `PUT /tasks/{task_id}` modifica titlul, descrierea si statusul task-ului.
- Partial update: `PATCH /tasks/{task_id}/complete` modifica doar campul `completed`.
- Delete: `DELETE /tasks/{task_id}` sterge task-ul.

Fiecare task este legat de `admin_id`, astfel incat un admin poate accesa doar task-urile proprii.

## Instalare si rulare

### 1. Cloneaza proiectul

```powershell
git clone <url-repository>
cd task-manager
```

### 2. Creeaza mediul virtual

```powershell
python -m venv venv
```

### 3. Activeaza mediul virtual

```powershell
venv\Scripts\activate
```

### 4. Instaleaza dependintele

```powershell
pip install -r requirements.txt
```

### 5. Configureaza fisierul `.env`

Creeaza sau actualizeaza fisierul `.env` in radacina proiectului:

```env
SECRET_KEY=super-secret-key-change-this-in-production
ALGORITHM=HS256
TOKEN_EXPIRE_MINUTES=60
DATABASE_PATH=task_manager.db
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=Admin12345
```

### 6. Porneste aplicatia

```powershell
python main.py
```

Sau direct cu Uvicorn:

```powershell
uvicorn main:app --reload
```

Aplicatia va fi disponibila la:

```text
http://127.0.0.1:8000
```

Documentatia API:

```text
http://127.0.0.1:8000/docs
```

## Configurari

Aplicatia foloseste variabile din fisierul `.env`:

| Variabila | Descriere | Exemplu |
| --- | --- | --- |
| `SECRET_KEY` | Cheia folosita pentru semnarea tokenurilor JWT | `super-secret-key-change-this-in-production` |
| `ALGORITHM` | Algoritmul JWT | `HS256` |
| `TOKEN_EXPIRE_MINUTES` | Durata de valabilitate a tokenului, in minute | `60` |
| `DATABASE_PATH` | Calea catre baza de date SQLite | `task_manager.db` |
| `ADMIN_EMAIL` | Emailul contului admin creat automat | `admin@example.com` |
| `ADMIN_PASSWORD` | Parola contului admin creat automat | `Admin12345` |

La prima pornire, aplicatia creeaza automat tabelele `admins` si `tasks`. Daca adminul configurat nu exista, acesta este creat automat.

## API Endpoint

### Health check

```http
GET /healthz
```

Raspuns:

```json
{
  "status": "ok"
}
```

### Autentificare

```http
POST /auth/login
```

Body de tip `form-data`:

| Camp | Valoare |
| --- | --- |
| `username` | Email admin |
| `password` | Parola admin |

Exemplu raspuns:

```json
{
  "access_token": "jwt-token",
  "token_type": "bearer",
  "email": "admin@example.com"
}
```

### Listare task-uri

```http
GET /tasks
```

Header:

```http
Authorization: Bearer jwt-token
```

Exemplu raspuns:

```json
[
  {
    "id": 1,
    "title": "Invata FastAPI",
    "description": "Documentare si testare endpoint-uri",
    "completed": false,
    "created_at": "2026-04-27T19:00:00+00:00",
    "admin_id": 1
  }
]
```

### Detalii task

```http
GET /tasks/{task_id}
```

### Creare task

```http
POST /tasks
```

Body JSON:

```json
{
  "title": "Task nou",
  "description": "Descriere task"
}
```

### Actualizare task

```http
PUT /tasks/{task_id}
```

Body JSON:

```json
{
  "title": "Task actualizat",
  "description": "Descriere actualizata",
  "completed": true
}
```

### Marcare task complet/necomplet

```http
PATCH /tasks/{task_id}/complete
```

Body JSON:

```json
{
  "completed": true
}
```

### Stergere task

```http
DELETE /tasks/{task_id}
```

Raspuns:

```json
{
  "message": "Task deleted successfully"
}
```

## Tehnologii folosite

- Python
- FastAPI
- Uvicorn
- SQLite
- Pydantic
- python-jose
- passlib
- python-dotenv
