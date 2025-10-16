from flask import Blueprint, request, jsonify, current_app
from . import db
from .models import Agent, Warehouse, Order, Assignment
from .allocation import allocate_for_day
from datetime import date

api_blueprint = Blueprint('api', __name__)

@api_blueprint.route('/warehouses', methods=['GET'])
def list_warehouses():
    whs = Warehouse.query.all()
    data = [
        {
            "id": w.id,
            "name": w.name,
            "latitude": w.latitude,
            "longitude": w.longitude
        }
        for w in whs
    ]
    return jsonify({"warehouses": data}), 200

@api_blueprint.route('/agents/<int:agent_id>/checkin', methods=['POST'])
def agent_checkin(agent_id):
    agent = Agent.query.get(agent_id)
    if not agent:
        return jsonify({"error": "Agent not found"}), 404
    agent.checked_in = True
    # reset daily counters if desired
    agent.used_km = 0.0
    agent.used_minutes = 0.0
    db.session.add(agent)
    db.session.commit()
    return jsonify({"message": f"Agent {agent_id} checked in successfully"}), 200

@api_blueprint.route('/agents/<int:agent_id>/checkout', methods=['POST'])
def agent_checkout(agent_id):
    agent = Agent.query.get(agent_id)
    if not agent:
        return jsonify({"error": "Agent not found"}), 404
    agent.checked_in = False
    db.session.add(agent)
    db.session.commit()
    return jsonify({"message": f"Agent {agent_id} checked out"}), 200

@api_blueprint.route('/orders', methods=['POST'])
def create_order():
    payload = request.get_json()
    required = ["warehouse_id", "latitude", "longitude"]
    for f in required:
        if f not in payload:
            return jsonify({"error": f"Missing field {f}"}), 400

    w = Warehouse.query.get(payload["warehouse_id"])
    if not w:
        return jsonify({"error": "Warehouse not found"}), 404

    o = Order(
        warehouse_id = payload["warehouse_id"],
        latitude = payload["latitude"],
        longitude = payload["longitude"],
        delivery_date = payload.get("delivery_date", date.today())
    )
    db.session.add(o)
    db.session.commit()

    return jsonify({
        "id": o.id,
        "warehouse_id": o.warehouse_id,
        "latitude": o.latitude,
        "longitude": o.longitude,
        "delivery_date": str(o.delivery_date)
    }), 201

@api_blueprint.route('/orders/unassigned', methods=['GET'])
def get_unassigned_orders():
    # Optional filter by warehouse or date
    wh_id = request.args.get("warehouse_id", type=int)
    dt = request.args.get("delivery_date")  # expect YYYY-MM-DD
    q = Order.query.filter_by(assigned=False)
    if wh_id is not None:
        q = q.filter_by(warehouse_id=wh_id)
    if dt:
        try:
            d0 = date.fromisoformat(dt)
            q = q.filter_by(delivery_date=d0)
        except ValueError:
            return jsonify({"error": "Invalid date format"}), 400

    orders = q.all()
    data = [
        {
            "id": o.id,
            "warehouse_id": o.warehouse_id,
            "latitude": o.latitude,
            "longitude": o.longitude,
            "delivery_date": str(o.delivery_date)
        }
        for o in orders
    ]
    return jsonify({"unassigned_orders": data}), 200

@api_blueprint.route('/agents/<int:agent_id>/assignments', methods=['GET'])
def get_agent_assignments(agent_id):
    agent = Agent.query.get(agent_id)
    if not agent:
        return jsonify({"error": "Agent not found"}), 404

    assignments = Assignment.query.filter_by(agent_id=agent_id).all()
    data = []
    for a in assignments:
        o = a.order
        data.append({
            "assignment_id": a.id,
            "order_id": o.id,
            "warehouse_id": o.warehouse_id,
            "order_latitude": o.latitude,
            "order_longitude": o.longitude,
            "distance_km": a.distance_km,
            "time_minutes": a.time_minutes,
            "date": str(a.date)
        })
    return jsonify({"assignments": data}), 200

@api_blueprint.route('/trigger_allocation', methods=['POST'])
def trigger_allocation():
    """Trigger allocation manually (for testing)."""
    payload = request.get_json(silent=True) or {}
    dt = payload.get("delivery_date")
    if dt:
        try:
            d0 = date.fromisoformat(dt)
        except ValueError:
            return jsonify({"error": "Invalid date format"}), 400
    else:
        d0 = None

    # run allocate
    allocate_for_day(delivery_date=d0)
    return jsonify({"message": "Allocation triggered", "date": str(d0 or date.today())}), 200
