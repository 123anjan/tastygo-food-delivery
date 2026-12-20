# TastyGo

A food ordering demo built with React, Vite, Django REST Framework, and Oracle Database.

## Features

- Browse restaurants and menus by cuisine, and search for dishes across restaurants.
- Add individual or multiple dishes to a cart, apply offers, and place orders.
- Register, sign in, and review order history.
- Pay with cash on delivery, Razorpay test mode, or the development-only simulated payment.

## Requirements

- Python 3.12 or newer
- Node.js and npm
- Oracle Database with a service name reachable from the backend

## Backend setup (Windows PowerShell)

```powershell
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `backend/.env` with your Oracle connection details and a private Django secret key. Keep this file local; it is excluded from Git. To enable Razorpay test payments, add test credentials from your Razorpay dashboard. Never use live credentials for local development.

Then run:

```powershell
python manage.py migrate
python manage.py seed_menu
python manage.py runserver
```

The simulated payment is only available while Django `DEBUG` is enabled and does not charge money.

## Frontend setup (Windows PowerShell)

In a second terminal:

```powershell
cd frontend
npm ci
Copy-Item .env.example .env
npm run dev
```

The frontend runs at `http://localhost:5173` and uses `VITE_API_URL` from `frontend/.env` to reach the backend.

## Checks

```powershell
cd frontend
npm run lint
npm run build
```

Backend tests can be run from `backend` with `python manage.py test`. The configured Oracle user must have permission to create the test database; otherwise, use a test settings configuration with an available database.

## GitHub Pages deployment

The GitHub Actions workflow publishes the frontend to:
`https://123anjan.github.io/tastygo-food-delivery/`

In the repository's **Settings → Secrets and variables → Actions → Variables**, add a `VITE_API_URL` variable containing the public base URL of a separately hosted Django API (for example, `https://api.example.com/api`). Configure that API to allow the Pages site in its CORS settings. GitHub Pages hosts only the static frontend; without a deployed API, menu loading, accounts, and order placement will not work online.

## Image attribution

Food imagery is sourced from [TheMealDB](https://www.themealdb.com/) and [Unsplash](https://unsplash.com/license). Their respective terms and attribution requirements apply to those images.
