# URL shortener with analytics

Django REST + Celery + Redis + Postgres backend, React (Vite) frontend.

## Run the backend
```bash
docker compose up --build
docker compose exec api python manage.py makemigrations links
docker compose exec api python manage.py migrate
docker compose exec api python manage.py createsuperuser
```
API: http://localhost:8000/api/  |  short links: http://localhost:8000/<code>/

## Run the frontend
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173 and sign in with the superuser you created.

## Optional: country tracking
Download GeoLite2-Country.mmdb from MaxMind and set GEOIP_PATH to its folder.

## Ideas to extend
- Registration endpoint and email verification
- QR code per link
- Tests with pytest-django (redirect caching, throttling, stats queries)
- Partition or roll up the Click table once it grows
