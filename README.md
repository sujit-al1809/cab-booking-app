# cab-booking-app

A full-stack Cab Booking web application built with Flask, SQLAlchemy, Flask-Security, Vue, and Axios.

## Project Overview

This project includes:

- Rider booking flow with fare estimation and ride history
- Driver dashboard for assigned rides and earnings summary
- Admin dashboard for monitoring rides and drivers
- Surge prediction AI endpoint using a trained model saved as `surge_model.pkl`
- Optional Celery + Redis weekly payout report generation

## Tech Stack

- Backend: Python, Flask, SQLAlchemy, Flask-Security, Flask-Mail
- Frontend: Vue 3, Axios, Vue Router
- Background jobs: Celery, Redis
- AI: scikit-learn Decision Tree surge predictor

## Folder Structure

- `backend/` - Flask API, models, Celery tasks, and AI predictor
- `frontend/` - Vue app for rider, driver, surge, and admin screens

## Installation Steps

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python train_surge_model.py
python app.py
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Optional Celery Worker and Beat Scheduler

```bash
cd backend
celery -A app.celery worker --loglevel=info
celery -A app.celery beat --loglevel=info
```

If you want Redis locally, run it on `redis://localhost:6379/0` or set `CELERY_BROKER_URL` and `CELERY_RESULT_BACKEND`.

## Full API Docs

### Auth

- `POST /api/auth/register`
- `POST /api/auth/login`

### Drivers

- `GET /api/drivers/available`
- `GET /api/drivers/dashboard`

### Rides

- `POST /api/rides/book`
- `GET /api/rides/<id>`
- `PUT /api/rides/<id>/status`
- `GET /api/rides/history`
- `POST /api/rides/estimate-fare`

### AI

- `POST /api/predict-surge`

#### Surge Prediction Input

```json
{
  "hour": 18,
  "day_of_week": 4,
  "active_rides": 120,
  "available_drivers": 30
}
```

#### Surge Prediction Output

```json
{
  "surge": true,
  "multiplier": 1.8,
  "reason": "Peak hour demand"
}
```

## Role Rules

- Riders can register, book rides, and view their own ride history
- Drivers can view their dashboard and update ride status only for assigned rides
- Admins can access all rides and driver data

## Model Training

The surge model is trained from synthetic data and saved to:

- `backend/instance/surge_model.pkl`

You can regenerate it with:

```bash
cd backend
python train_surge_model.py
```

## Git Setup

If you want to publish this as a new repository, run:

```bash
echo "# cab-booking-app" >> README.md
git init
git add README.md
git commit -m "first commit"
git branch -M main
git remote add origin https://github.com/sujit-al1809/cab-booking-app.git
git push -u origin main
```

## Notes

- The app uses token-based Flask-Security authentication.
- Celery email delivery is suppressed by default unless you set `MAIL_SUPPRESS_SEND=false`.
- The frontend proxies `/api` to the Flask backend during development.
