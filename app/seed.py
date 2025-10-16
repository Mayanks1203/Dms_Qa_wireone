import random
from datetime import date, timedelta
from .models import Warehouse, Agent, Order
from . import db
from flask import current_app

def seed_data(num_warehouses=10, agents_per_wh=20, orders_per_day=600):
    """
    orders_per_day is *per warehouse* or total? Adjust accordingly.
    """
    # clear existing
    db.drop_all()
    db.create_all()

    # example city bounding box (latitude and longitude ranges) for test city
    lat_min, lat_max = 19.0, 19.2
    lon_min, lon_max = 72.8, 73.0

    warehouses = []
    for i in range(num_warehouses):
        w = Warehouse(
            name=f"WH_{i}",
            latitude=random.uniform(lat_min, lat_max),
            longitude=random.uniform(lon_min, lon_max)
        )
        warehouses.append(w)
        db.session.add(w)
    db.session.commit()

    for w in warehouses:
        for j in range(agents_per_wh):
            a = Agent(
                name=f"Agent_{w.id}_{j}",
                warehouse_id=w.id
            )
            db.session.add(a)
    db.session.commit()

    # generate orders for today (or multiple days)
    today = date.today()
    for w in warehouses:
        for k in range(orders_per_day):
            o = Order(
                warehouse_id = w.id,
                latitude = random.uniform(lat_min, lat_max),
                longitude = random.uniform(lon_min, lon_max),
                delivery_date = today
            )
            db.session.add(o)
    db.session.commit()
    print("Seeding done: warehouses, agents, orders.")

if __name__ == "__main__":
    # This will work if you set up a Flask app context
    from . import create_app
    app = create_app()
    with app.app_context():
        seed_data()
