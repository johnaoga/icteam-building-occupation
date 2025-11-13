from datetime import date, datetime
from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required
from sqlalchemy import select
from . import db
from .models import Building, Floor, Office, OfficeCellMapping, OccupancySnapshot

main_bp = Blueprint("main", __name__)


def ratio_to_color(ratio: float) -> str:
    # 0.0 -> green (#22c55e), 1.0 -> red (#ef4444)
    r1, g1, b1 = (34, 197, 94)
    r2, g2, b2 = (239, 68, 68)
    r = int(r1 + (r2 - r1) * ratio)
    g = int(g1 + (g2 - g1) * ratio)
    b = int(b1 + (b2 - b1) * ratio)
    return f"rgb({r}, {g}, {b})"


@main_bp.route("/")
@login_required
def index():
    # default to first building and today
    building = Building.query.order_by(Building.id.asc()).first()
    if not building:
        return render_template("empty.html")
    return redirect(url_for("main.building_view", building_id=building.id))


@main_bp.route("/building")
@login_required
def building_view():
    building_id = request.args.get("building_id", type=int)
    date_str = request.args.get("date")
    snap_date = date.today()
    if date_str:
        try:
            snap_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            pass

    buildings = Building.query.order_by(Building.name).all()
    if not building_id and buildings:
        building_id = buildings[0].id

    building = Building.query.get_or_404(building_id)
    floors = (
        Floor.query.filter_by(building_id=building.id)
        .order_by(Floor.number.asc())
        .all()
    )

    # Build a mapping for quick lookup: (floor_number, cell_number) -> (occupied, capacity)
    cell_data = {}
    if floors:
        floor_numbers = [f.number for f in floors]
        mappings = (
            db.session.execute(
                select(OfficeCellMapping).where(
                    OfficeCellMapping.building_id == building.id,
                    OfficeCellMapping.floor_number.in_(floor_numbers),
                )
            )
            .scalars()
            .all()
        )
        office_ids = {m.office_id for m in mappings}
        occ = (
            db.session.execute(
                select(OccupancySnapshot).where(
                    OccupancySnapshot.snapshot_date == snap_date,
                    OccupancySnapshot.office_id.in_(office_ids) if office_ids else False,
                )
            )
            .scalars()
            .all()
        )
        occ_by_office = {o.office_id: o.occupied for o in occ}
        office_caps = {o.id: o.capacity for o in Office.query.filter(Office.id.in_(office_ids)).all()} if office_ids else {}
        for m in mappings:
            x = occ_by_office.get(m.office_id, 0)
            y = office_caps.get(m.office_id, 0)
            cell_data[(m.floor_number, m.cell_number)] = (x, y)

    # For rendering, assume cells are numbered from 1..N per floor
    # Determine max cell per floor
    max_cells_per_floor = {}
    for f in floors:
        cells = [c for (fn, c) in cell_data.keys() if fn == f.number]
        max_cells_per_floor[f.number] = max(cells) if cells else 0

    return render_template(
        "building.html",
        buildings=buildings,
        building=building,
        floors=floors,
        snap_date=snap_date,
        cell_data=cell_data,
        max_cells_per_floor=max_cells_per_floor,
        ratio_to_color=ratio_to_color,
    )
