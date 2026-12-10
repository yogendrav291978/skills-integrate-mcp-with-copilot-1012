# Mergington High School Activities API

A simple FastAPI application that lets students view extracurricular activities and lets teachers manage registrations.

## Features

- View all available extracurricular activities
- View participant lists without signing in
- Allow authenticated teachers to register or unregister students

## Getting Started

1. Install the dependencies:

   ```
   pip install -r requirements.txt
   ```

2. Create a teacher account. The script prompts for credentials and stores a password hash in the local, git-ignored `src/teachers.json` file:

   ```
   python src/create_teacher.py
   ```

3. Run the application from the repository root:

   ```
   uvicorn src.app:app --reload
   ```

4. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

Use the account icon in the top-right corner of the activity page to log in as a teacher. Set `COOKIE_SECURE=true` when serving the application over HTTPS.

## API Endpoints

| Method | Endpoint                                                          | Description                                                   |
| ------ | ----------------------------------------------------------------- | ------------------------------------------------------------- |
| GET    | `/activities`                                                     | Publicly list activities and participant details             |
| GET    | `/auth/me`                                                        | Check whether the current browser is logged in as a teacher   |
| POST   | `/auth/login`                                                     | Log in with a teacher username and password                   |
| POST   | `/auth/logout`                                                    | Log out the current teacher                                   |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Register a student (teacher login required)                   |
| DELETE | `/activities/{activity_name}/unregister?email=student@mergington.edu` | Unregister a student (teacher login required)              |

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

Activity and participant data remains in memory and resets when the server restarts. Teacher credentials are stored separately as password hashes in `src/teachers.json`; teacher sessions expire after one hour and are also held in memory.
