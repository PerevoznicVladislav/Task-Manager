# Task Manager 

Aplicatie web pentru gestionarea task-urilor, construita cu FastAPI, SQLite si autentificare JWT. Proiectul include un API REST pentru operatii CRUD si o interfata statica servita din folderul `static`.

## Functionalitati

- Autentificare admin cu email si parola prin pagina Admin Login
- Generare token JWT pentru acces securizat la API si pastrarea sesiunii in browser
- Dashboard pentru administrarea task-urilor utilizatorului autentificat
- Afisarea emailului cu care adminul s-a autentificat
- Creare task nou pe baza de titlu si descriere
- Listare task-uri cu optiuni de cautare, sortare si filtrare
- Editare task existent
- Marcare task ca finalizat sau redeschidere task finalizat
- Stergere task cu confirmare inainte de eliminare
- Afisare statistici pentru task-uri totale, finalizate si deschise
- Afisare progres in functie de numarul task-urilor finalizate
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

## Cum functioneaza aplicatia pentru end-user

Aplicatia este gandita ca un dashboard simplu de administrare a task-urilor. Dupa accesarea aplicatiei in browser, utilizatorul vede pagina de autentificare `Admin login`, unde introduce emailul si parola contului de admin. Datele sunt trimise catre endpoint-ul de autentificare, iar serverul verifica parola folosind hash-ul salvat in baza de date. Daca autentificarea reuseste, aplicatia primeste un token JWT, il salveaza in browser si il foloseste pentru cererile urmatoare catre API.

Dupa autentificare, utilizatorul este redirectionat catre dashboard. In partea de sus a paginii este afisat titlul aplicatiei si emailul contului autentificat, astfel incat utilizatorul poate vedea clar cu ce cont admin lucreaza. Tot in aceasta zona este disponibil butonul `Logout`, prin care sesiunea este inchisa, tokenul este sters din browser, iar utilizatorul revine la pagina de login.

In partea stanga a dashboardului se afla sectiunea `Task nou`. Aici utilizatorul completeaza campul `Titlu` si, optional, campul `Descriere`. Dupa apasarea butonului `Adauga task`, aplicatia trimite datele catre API, creeaza task-ul in baza de date si il adauga imediat in lista de task-uri. Task-ul nou apare in lista impreuna cu titlul, descrierea, data crearii si statusul sau initial, `pending`.

In partea principala a dashboardului se afla `Lista taskuri`. Fiecare task afisat poate fi administrat prin actiunile disponibile:

- `Edit`: incarca datele task-ului in formularul din stanga, unde utilizatorul poate modifica titlul si descrierea. Dupa salvare, task-ul este actualizat in lista.
- `Complete`: marcheaza task-ul ca finalizat. Dupa finalizare, task-ul primeste statusul `completed`, iar titlul este afisat ca task incheiat.
- `Reopen`: apare pentru task-urile deja finalizate si permite trecerea lor inapoi in starea `pending`.
- `Delete`: deschide o fereastra de confirmare, iar dupa confirmare task-ul este sters definitiv din baza de date.

Lista poate fi cautata si organizata direct din interfata. Campul de cautare permite gasirea unui task dupa titlu sau descriere. Selectorul de sortare permite ordonarea task-urilor dupa:

- `Newest`: cele mai noi task-uri apar primele.
- `Oldest`: cele mai vechi task-uri apar primele.
- `Completed first`: task-urile finalizate apar primele.
- `Pending first`: task-urile nefinalizate apar primele.

Aplicatia include si filtre rapide pentru lista: `All`, `Pending` si `Completed`. Prin aceste filtre, utilizatorul poate vedea toate task-urile, doar task-urile deschise sau doar task-urile finalizate.

Sub formularul de creare se afla zona de statistici. Aceasta contine trei carduri care afiseaza numarul total de task-uri, numarul task-urilor `Done` si numarul task-urilor `Open`. Mai jos este afisata bara de progres, calculata automat in functie de raportul dintre task-urile finalizate si numarul total de task-uri. De exemplu, daca utilizatorul are 10 task-uri in total si 4 sunt finalizate, progresul afisat va fi 40%.

Toate operatiile efectuate in dashboard sunt legate de adminul autentificat. Fiecare task este salvat cu `admin_id`, iar API-ul returneaza doar task-urile care apartin contului curent.

## Cum functioneaza API-ul CRUD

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
