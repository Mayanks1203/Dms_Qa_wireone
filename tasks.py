from app import celery
from datetime import date
from app.allocation import allocate_for_day

@celery.task
def run_daily_allocation(delivery_date=None):
    if delivery_date is None:
        delivery_date = date.today()
    allocate_for_day(delivery_date)
