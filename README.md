
# Job Application Tracker

A Flask REST API designed to help job seekers organize their applications, track progress, and manage follow-up dates.

## Setup

1. Create a virtual environment:

   ```powershell
   python -m venv .venv
   ```

2. Activate the virtual environment:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

3. Install the required dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Create a local environment configuration file:

   ```powershell
   Copy-Item .env.example .env
   ```

   Replace the placeholder values with your local configuration.

5. Configure Flask and apply database migrations:

   ```powershell
   $env:FLASK_APP = 'job_tracker:create_app("development")'
   flask db upgrade
   ```

6. Start the Flask development server:

   ```powershell
   flask run
   ```

   The development server will be available at http://127.0.0.1:5000.

## Environment Variables

This project uses environment variables to manage database configuration and authentication securely.

- `DATABASE_URL`: Specifies the database connection used by the application.
- `JWT_SECRET`: A secret key used to sign and verify JSON Web Tokens (JWTs) for user authentication.

Use `.env.example` as a template for your local `.env` file and replace the placeholder values with your own configuration.

Never commit the `.env` file or share real secrets. The `.gitignore` file keeps `.env` out of version control, and `.dockerignore` prevents it from being copied into the Docker image.

## Database Migrations

This project uses Flask-Migrate and Alembic to manage database schema changes through the Flask CLI.

The migration repository has already been initialized, and existing migration files are included in the project.

To apply existing migrations to your local database, run:

```powershell
$env:FLASK_APP = 'job_tracker:create_app("development")'
flask db upgrade
```

When making changes to database models, developers can generate and apply a new migration using:

```powershell
flask db migrate -m "Describe database changes"
flask db upgrade
```

To check the current migration revision, run:

```powershell
flask db current
```

Migration files should be committed to Git, but local SQLite database files should remain ignored.

## Running with Docker Compose

Docker Compose allows the Flask API and PostgreSQL database to run together in separate containers without requiring a local PostgreSQL installation.

### Prerequisites

- Git
- Docker Desktop or Docker Engine with Docker Compose
- PowerShell for the example commands below

Make sure Docker is running before continuing.

### 1. Clone the repository

```powershell
git clone -b unit-2-users https://github.com/E-Cohen9/-job-application-tracker.git
cd ./-job-application-tracker
```

### 2. Configure environment variables

Create a local environment file using the provided template:

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace the JWT_SECRET placeholder with a strong, randomly generated secret.

If Python is installed, you can generate a secret using:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Store the generated value as JWT_SECRET in your local `.env` file. Do not share or commit this value.

Docker Compose supplies the PostgreSQL DATABASE_URL directly to the web container.

The database service uses the following local development settings:

- Database host: db
- Database port: 5432
- Database name: job_db
- Database user: job_user
- Database password: job_password

These database credentials are intended for local development only and should be replaced with secure configuration before a public production deployment.

### 3. Build and start the containers

From the project root, run:

```powershell
docker compose up --build -d
```

This builds the API image and starts the web and PostgreSQL containers.

The web service waits until the database passes its healthcheck before starting.

To check the status of both containers, run:

```powershell
docker compose ps
```

To view the container logs, run:

```powershell
docker compose logs --tail=20 db
docker compose logs --tail=20 web
```

The API will be available at http://localhost:8000.

### 4. Apply database migrations

Run the existing migrations inside the web container:

```powershell
docker compose exec web flask --app "job_tracker:create_app('production')" db upgrade
```

Verify the current migration revision:

```powershell
docker compose exec web flask --app "job_tracker:create_app('production')" db current
```

The current revision should be marked as head.

### 5. Verify the API is running

Send a request to the health endpoint:

```powershell
Invoke-RestMethod -Method Get -Uri "http://localhost:8000/health"
```

Expected JSON response:

```json
{
  "status": "ok"
}
```

### 6. Register a test user

```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:8000/auth/register" -ContentType "application/json" -Body '{"email":"docker-test@example.com","password":"TestPassword123!"}'
```

This creates a fictional test user.

If the account already exists, skip registration and continue to login.

### 7. Log in and obtain an authentication token

```powershell
$login = Invoke-RestMethod -Method Post -Uri "http://localhost:8000/auth/login" -ContentType "application/json" -Body '{"email":"docker-test@example.com","password":"TestPassword123!"}'
```

Prepare the authorization headers:

```powershell
$headers = @{ Authorization = "Bearer $($login.token)" }
```

The token is required when accessing protected application endpoints.

Do not share or commit authentication tokens.

### 8. Create a test job application

```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:8000/applications" -Headers $headers -ContentType "application/json" -Body '{"job_title":"Persistence Test","company":"Persistence Test Corp","status":"applied","date_applied":"2026-12-20","notes":"Testing data persistence across Docker container restarts"}'
```

The API should return the newly created job application, including its unique ID and timestamps.

List the user's job applications:

```powershell
Invoke-RestMethod -Method Get -Uri "http://localhost:8000/applications" -Headers $headers | ConvertTo-Json -Depth 5
```

Confirm that Persistence Test Corp appears in the response. Record its ID and creation timestamp for comparison after restarting the containers.

### 9. Verify data persistence

Stop and remove the containers:

```powershell
docker compose down
```

Restart the containers:

```powershell
docker compose up -d
```

Once the database is healthy and the web service is running, list the job applications again using the same PowerShell session:

```powershell
Invoke-RestMethod -Method Get -Uri "http://localhost:8000/applications" -Headers $headers | ConvertTo-Json -Depth 5
```

If the authentication token has expired, repeat the login step before listing the applications.

Confirm that Persistence Test Corp still exists with the same ID and creation timestamp.

The PostgreSQL database uses a named Docker volume called job_tracker_db_data. This volume preserves the database schema and stored records even when the containers are removed and recreated.

Do not use docker compose down -v unless you intentionally want to delete the stored database data.

### 10. Stop the application

When finished, stop the containers using:

```powershell
docker compose down
```

The database volume will remain available for the next startup.

## API Endpoints

| Method | Endpoint | Authentication |
| --- | --- | --- |
| GET | /health | Public |
| POST | /auth/register | Public |
| POST | /auth/login | Public |
| GET | /profile | Required |
| PATCH | /profile | Required |
| POST | /applications | Required |
| GET | /applications | Required |
| GET | /applications/{id} | Owner only |
| PATCH | /applications/{id} | Owner only |
| DELETE | /applications/{id} | Owner only |
| GET | /admin/stats | Admin only |

## Security

- Passwords are stored as hashes.
- Protected endpoints require a valid JWT.
- Users can only access and modify their own job applications.
- Administrative endpoints require an administrator role.
- Environment secrets are excluded from Git and the Docker build context.
