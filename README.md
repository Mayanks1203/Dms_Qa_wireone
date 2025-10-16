# Delivery Management System (DMS)

## Overview  
This project simulates a last-mile delivery assignment engine. Each morning, agents check in to a warehouse, and orders (already at the warehouse) are assigned to agents under constraints of time, distance, and profitability.

## Tech Stack  
- Python + Flask  
- Flask-SQLAlchemy (with MySQL)  
- Celery (with Redis) for background scheduling  
- (Optional) Flask-Migrate for DB migrations

## Setup Instructions

1. Install dependencies  
   ```bash
   pip install -r requirements.txt
2Setup MySQL database (e.g. dms_db) and set DATABASE_URL env var if non-default.

3.Run seed script to populate test data:

python -c "from app import create_app; from app.seed import seed_data; app = create_app();  \
with app.app_context(): seed_data()"


4.Start Redis server (for Celery broker & backend).

5.Start Celery worker:

python celery_worker.py worker --loglevel=info


or via celery -A celery_worker.celery worker -l info.

6.Start Flask web server (for APIs etc.):

python run.py


7.Trigger allocation (via Celery task) manually or via scheduled job. Example:

from tasks import run_daily_allocation
run_daily_allocation.delay()