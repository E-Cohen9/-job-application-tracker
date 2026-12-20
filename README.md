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

5. Start the Flask development server:

   ```powershell
   $env:FLASK_APP = 'job_tracker:create_app("development")'
   flask run
   ```

   The development server will be available at http://127.0.0.1:5000.
## Environment Variables

This project uses environment variables to manage database configuration and authentication securely.

- `DATABASE_URL`: Specifies the database connection used by the application.
- `JWT_SECRET`: A secret key intended for signing and verifying JSON Web Tokens (JWTs) for user authentication.

These values should be stored in a local `.env` file. Use `.env.example` as a template and replace the placeholder values with your own configuration.

Never commit the `.env` file or share real secrets. The `.gitignore` file keeps `.env` out of version control.

## Database Migrations

This project uses Flask-Migrate and Alembic to manage database schema changes through the Flask CLI.

Once migration files have been created and committed to the repository, new developers can prepare their local database by running:

```powershell
flask db upgrade
```

When making changes to database models, developers can generate and apply a new migration using:

```powershell
flask db migrate -m "Describe database changes"
flask db upgrade
```

Migration files should be committed to Git, but local SQLite database files should remain ignored.

Database migrations have not yet been initialized for this project. The initial migration repository will be created using:

```powershell
flask db init
```
