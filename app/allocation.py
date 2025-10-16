import math
from datetime import date
from .models import Warehouse, Agent, Order, Assignment
from . import db
from flask import current_app

def haversine(lat1, lon1, lat2, lon2):
    # returns distance in km (simple version)
    R = 6371  # Earth radius in km
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2) ** 2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def allocate_for_day(delivery_date: date = None):
    """Run allocation for all warehouses for the given date."""
    if delivery_date is None:
        delivery_date = date.today()

    warehouses = Warehouse.query.all()

    max_hours = current_app.config["MAX_AGENT_HOURS"]
    max_km = current_app.config["MAX_AGENT_KM"]
    minutes_per_km = current_app.config["MINUTES_PER_KM"]

    for wh in warehouses:
        # fetch agents checked in
        agents = Agent.query.filter_by(warehouse_id=wh.id, checked_in=True).all()
        # fetch orders for this warehouse not yet assigned (for this date)
        orders = Order.query.filter_by(
            warehouse_id=wh.id,
            assigned=False,
            delivery_date=delivery_date
        ).all()

        # optionally sort orders by distance from warehouse (ascending)
        orders_sorted = sorted(
            orders,
            key=lambda o: haversine(wh.latitude, wh.longitude, o.latitude, o.longitude)
        )

        for agent in agents:
            # reset agent's daily counters (or these counters can be per-day tables)
            agent.used_km = 0
            agent.used_minutes = 0
            db.session.add(agent)

            for order in orders_sorted:
                if order.assigned:
                    continue

                dist = haversine(wh.latitude, wh.longitude, order.latitude, order.longitude)
                time_needed = dist * minutes_per_km

                if (agent.used_km + dist <= max_km) and (agent.used_minutes + time_needed <= max_hours * 60):
                    # assign
                    order.assigned = True
                    order.assigned_agent_id = agent.id

                    assignment = Assignment(
                        agent_id=agent.id,
                        order_id=order.id,
                        distance_km=dist,
                        time_minutes=time_needed,
                        date=delivery_date
                    )
                    agent.used_km += dist
                    agent.used_minutes += time_needed

                    db.session.add(order)
                    db.session.add(assignment)
                    db.session.add(agent)

            # commit after each agent to persist partial assignments
            db.session.commit()
