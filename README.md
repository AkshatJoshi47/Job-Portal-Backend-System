## Job Portal Backend (Flask + MySQL)

Simple, clean REST-only backend for a Job Portal system using **Flask**, **MySQL**, **SQLAlchemy**, and **JWT**.  
Designed to be an easy-to-understand project for a fresher backend portfolio.

### Tech Stack

- **Backend**: Python, Flask
- **Database**: MySQL with SQLAlchemy ORM
- **Auth**: JWT (JSON Web Tokens)
- **Security**: Password hashing using `werkzeug.security`

### Features

- **User authentication with JWT**
- **Role-based access**:
  - `applicant`
  - `recruiter`
  - `admin`
- **Recruiters**:
  - Create, update, delete job postings
- **Applicants**:
  - View jobs
  - Apply to jobs
- **Data models**:
  - Users
  - Jobs
  - Applications
- **Protected routes** secured via JWT
- **Basic validation and error handling** for requests

---

### Project Structure

```text
run.py
app/
  __init__.py
  config.py
  models.py
  auth.py
  routes/
    __init__.py
    jobs.py
    applications.py
requirements.txt
README.md
```

---

### Setup & Run Locally

#### 1. Create and activate virtual environment

```bash
python -m venv venv
venv\Scripts\activate  # On Windows (PowerShell / CMD)
# source venv/bin/activate  # On Linux / macOS
```

#### 2. Install dependencies

```bash
pip install -r requirements.txt
```

#### 3. Configure environment variables

Set the following environment variables before running the app.
Example for **Windows PowerShell**:

```powershell
$env:DB_USER="root"
$env:DB_PASSWORD="your_password"
$env:DB_HOST="localhost"
$env:DB_PORT="3306"
$env:DB_NAME="job_portal"
$env:JWT_SECRET_KEY="a_very_secret_key_here"
```

You can also use the included template file `env.example` as a reference for the required variables.

> Make sure the database (`job_portal` above) exists in MySQL.

#### 4. Create tables

You can create the tables with a small Python snippet using the app context:

```bash
python
```

```python
from app import create_app, db

app = create_app()
with app.app_context():
    db.create_all()
```

#### 5. Run the server

```bash
python run.py
```

The API will be available at `http://localhost:5000`.

---

### Example API Endpoints

Base URL: `http://localhost:5000`

#### Auth

- **Register**
  - **POST** `/api/auth/register`
  - Body:

    ```json
    {
      "name": "John Doe",
      "email": "john@example.com",
      "password": "password123",
      "role": "applicant" // or "recruiter" or "admin"
    }
    ```

- **Login**
  - **POST** `/api/auth/login`
  - Body:

    ```json
    {
      "email": "john@example.com",
      "password": "password123"
    }
    ```

  - Response includes `token` (JWT). Use this in the `Authorization` header:

    ```http
    Authorization: Bearer <token_here>
    ```

- **Get current user**
  - **GET** `/api/auth/me`
  - Headers: `Authorization: Bearer <token>`

---

#### Jobs

- **List all jobs (public)**
  - **GET** `/api/jobs/`

- **Get job by id (public)**
  - **GET** `/api/jobs/<job_id>`

- **Create job (recruiter/admin only)**
  - **POST** `/api/jobs/`
  - Headers: `Authorization: Bearer <token>`
  - Body:

    ```json
    {
      "title": "Backend Developer",
      "description": "Build and maintain APIs.",
      "company": "Tech Corp",
      "location": "Remote",
      "salary": "8-12 LPA"
    }
    ```

- **Update job (owner recruiter or admin)**
  - **PUT** `/api/jobs/<job_id>`
  - Headers: `Authorization: Bearer <token>`
  - Body: any subset of job fields to update.

- **Delete job (owner recruiter or admin)**
  - **DELETE** `/api/jobs/<job_id>`
  - Headers: `Authorization: Bearer <token>`

---

#### Applications

- **Apply to a job (applicant only)**
  - **POST** `/api/applications/`
  - Headers: `Authorization: Bearer <token>`
  - Body:

    ```json
    {
      "job_id": 1,
      "resume_text": "My experience and skills ...",
      "cover_letter": "I am very interested in this role..."
    }
    ```

- **View my applications (applicant only)**
  - **GET** `/api/applications/my`
  - Headers: `Authorization: Bearer <token>`

---

### Notes

- This project intentionally keeps the logic **simple and readable**, suitable for a fresher portfolio.
- There is **no frontend**; you can test APIs using tools like Postman, Thunder Client, or curl.
- Feel free to extend this with pagination, search/filtering, and more detailed validation as a next step.


