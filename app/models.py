from . import db
from datetime import date

class Warehouse(db.Model):
    __tablename__ = "warehouses"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    agents = db.relationship("Agent", back_populates="warehouse")
    orders = db.relationship("Order", back_populates="warehouse")

class Agent(db.Model):
    __tablename__ = "agents"
    id = db.Column(db.Integer, primary_key=True)
    warehouse_id = db.Column(db.Integer, db.ForeignKey("warehouses.id"))
    name = db.Column(db.String(100))
    checked_in = db.Column(db.Boolean, default=False)
    # track daily stats
    used_km = db.Column(db.Float, default=0.0)
    used_minutes = db.Column(db.Float, default=0.0)

    warehouse = db.relationship("Warehouse", back_populates="agents")
    assignments = db.relationship("Assignment", back_populates="agent")

class Order(db.Model):
    __tablename__ = "orders"
    id = db.Column(db.Integer, primary_key=True)
    warehouse_id = db.Column(db.Integer, db.ForeignKey("warehouses.id"))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    assigned = db.Column(db.Boolean, default=False)
    assigned_agent_id = db.Column(db.Integer, db.ForeignKey("agents.id"), nullable=True)
    delivery_date = db.Column(db.Date, default=date.today)

    warehouse = db.relationship("Warehouse", back_populates="orders")
    assignment = db.relationship("Assignment", back_populates="order", uselist=False)

class Assignment(db.Model):
    __tablename__ = "assignments"
    id = db.Column(db.Integer, primary_key=True)
    agent_id = db.Column(db.Integer, db.ForeignKey("agents.id"))
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"))
    distance_km = db.Column(db.Float)
    time_minutes = db.Column(db.Float)
    date = db.Column(db.Date)

    agent = db.relationship("Agent", back_populates="assignments")
    order = db.relationship("Order", back_populates="assignment")
