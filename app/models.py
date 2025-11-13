from flask_login import UserMixin
from . import db, login_manager


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class Building(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    floors = db.relationship("Floor", backref="building", cascade="all, delete-orphan")


class Floor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    building_id = db.Column(db.Integer, db.ForeignKey("building.id"), nullable=False)
    number = db.Column(db.Integer, nullable=False)
    sides = db.relationship("Side", backref="floor", cascade="all, delete-orphan", order_by="Side.position")
    offices = db.relationship("Office", backref="floor", cascade="all, delete-orphan")

    __table_args__ = (
        db.UniqueConstraint("building_id", "number", name="uq_building_floor_number"),
    )


class Side(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    floor_id = db.Column(db.Integer, db.ForeignKey("floor.id"), nullable=False)
    name = db.Column(db.String(120), nullable=True)
    position = db.Column(db.Integer, nullable=False, default=0)  # order across the table
    # layout hint: merged empty column between sides is handled in template


class Office(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    building_id = db.Column(db.Integer, db.ForeignKey("building.id"), nullable=False)
    floor_id = db.Column(db.Integer, db.ForeignKey("floor.id"), nullable=False)
    side_id = db.Column(db.Integer, db.ForeignKey("side.id"), nullable=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    capacity = db.Column(db.Integer, nullable=False, default=0)

    side = db.relationship("Side")


class OfficeCellMapping(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    building_id = db.Column(db.Integer, db.ForeignKey("building.id"), nullable=False)
    floor_number = db.Column(db.Integer, nullable=False)
    cell_number = db.Column(db.Integer, nullable=False)
    office_id = db.Column(db.Integer, db.ForeignKey("office.id"), nullable=False)

    office = db.relationship("Office")

    __table_args__ = (
        db.UniqueConstraint("building_id", "floor_number", "cell_number", name="uq_cell_triplet"),
    )


class OccupancySnapshot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    snapshot_date = db.Column(db.Date, nullable=False, index=True)
    office_id = db.Column(db.Integer, db.ForeignKey("office.id"), nullable=False)
    occupied = db.Column(db.Integer, nullable=False, default=0)

    office = db.relationship("Office")

    __table_args__ = (
        db.UniqueConstraint("snapshot_date", "office_id", name="uq_snapshot_office"),
    )


# Optional: person/membership placeholders for future API ingestion
class Person(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    room_number = db.Column(db.String(64), nullable=True)


class Membership(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    person_id = db.Column(db.Integer, db.ForeignKey("person.id"), nullable=False)
    org = db.Column(db.String(255), nullable=True)

