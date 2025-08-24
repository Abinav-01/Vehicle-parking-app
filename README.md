# Vehicle Parking App

A full-stack application for managing vehicle parking, featuring a Python Flask backend and a Vue.js frontend. This app supports user and admin roles, parking management, CSV export, scheduled jobs, and caching.

## Features
- User registration, login, and dashboard
- Admin dashboard and management
- Parking slot management
- CSV export functionality
- Scheduled jobs (using Celery)
- Caching for performance

## Project Structure
```
Vehicle Parking App/
├── Backend/
│   ├── app.py
│   ├── model.py
│   ├── tasks.py
│   ├── cache_utils.py
│   ├── celery_config.py
│   ├── scheduled_jobs.py
│   ├── routes/
│   │   ├── admin.py
│   │   ├── auth.py
│   │   └── user.py
│   └── ...
├── frontend/
│   ├── src/
│   │   ├── App.vue
│   │   ├── main.js
│   │   └── components/
│   │       ├── AdminDashboard.vue
│   │       ├── UserDashboard.vue
│   │       ├── Login.vue
│   │       ├── UserLogin.vue
│   │       ├── UserRegister.vue
│   │       └── CSVExport.vue
│   └── ...
├── package.json
└── requirements.txt
```

## Backend
- **Framework:** Flask
- **Task Queue:** Celery
- **Caching:** Custom utilities
- **Scheduled Jobs:** Celery Beat
- **Configuration:** `.env` file for environment variables

### Running the Backend
1. Install dependencies:
   ```bash
   pip install -r Backend/requirements.txt
   ```
2. Start the Flask server:
   ```bash
   python Backend/app.py
   ```
3. Start Celery worker:
   ```bash
   python Backend/run_celery.py
   ```

## Frontend
- **Framework:** Vue.js

### Running the Frontend
1. Install dependencies:
   ```bash
   cd frontend
   npm install
   ```
2. Start the development server:
   ```bash
   npm run serve
   ```

## Environment Variables
Copy `Backend/env_example.txt` to `Backend/.env` and update values as needed.

## Testing
- Backend tests: `test_celery.py`, `test_csv_export.py`

## Documentation
- Caching: `Backend/README_CACHING.md`
- Scheduled Jobs: `Backend/README_SCHEDULED_JOBS.md`

## License
MIT
