from app import create_app, db
from flask_migrate import Migrate  # optional, if you want migrations
from app import models

app = create_app()
migrate = Migrate(app, db)

@app.route("/")
def index():
    return "Delivery Management System Running"

if __name__ == "__main__":
    app.run(debug=True)
