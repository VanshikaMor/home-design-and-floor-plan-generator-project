from flask import Flask, request, jsonify, render_template
from database import get_connection, create_tables

app = Flask(__name__)

QUALITY_RATES = {
    "Basic": 1500,
    "Standard": 2000,
    "Premium": 2800
}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/projects", methods=["POST"])
def create_project():
    data = request.get_json()

    project_name = data.get("project_name")
    owner_name = data.get("owner_name", "")
    plot_type = data.get("plot_type", "Residential")
    floors = data.get("floors", 1)
    construction_quality = data.get("construction_quality", "Standard")
    land_width = data.get("land_width", 40)
    land_length = data.get("land_length", 60)

    if not project_name:
        return jsonify({
            "success": False,
            "message": "Project name is required."
        }), 400

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO projects (
            project_name,
            owner_name,
            plot_type,
            floors,
            construction_quality,
            land_width,
            land_length
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        project_name,
        owner_name,
        plot_type,
        floors,
        construction_quality,
        land_width,
        land_length
    ))

    project_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return jsonify({
        "success": True,
        "message": "Project created successfully.",
        "project_id": project_id
    }), 201


@app.route("/api/projects", methods=["GET"])
def get_projects():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM projects
        ORDER BY created_at DESC
    """)

    projects = cursor.fetchall()
    connection.close()

    project_list = []

    for project in projects:
        project_list.append(dict(project))

    return jsonify({
        "success": True,
        "projects": project_list
    })


@app.route("/api/projects/<int:project_id>", methods=["GET"])
def get_project(project_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM projects
        WHERE id = ?
    """, (project_id,))

    project = cursor.fetchone()

    if not project:
        connection.close()
        return jsonify({
            "success": False,
            "message": "Project not found."
        }), 404

    cursor.execute("""
        SELECT * FROM rooms
        WHERE project_id = ?
    """, (project_id,))

    rooms = cursor.fetchall()

    cursor.execute("""
        SELECT * FROM furniture
        WHERE project_id = ?
    """, (project_id,))

    furniture_items = cursor.fetchall()

    connection.close()

    return jsonify({
        "success": True,
        "project": dict(project),
        "rooms": [dict(room) for room in rooms],
        "furniture": [dict(item) for item in furniture_items]
    })


@app.route("/api/projects/<int:project_id>", methods=["PUT"])
def update_project(project_id):
    data = request.get_json()

    project_name = data.get("project_name")
    owner_name = data.get("owner_name")
    plot_type = data.get("plot_type")
    floors = data.get("floors")
    construction_quality = data.get("construction_quality")
    land_width = data.get("land_width")
    land_length = data.get("land_length")

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id FROM projects
        WHERE id = ?
    """, (project_id,))

    project = cursor.fetchone()

    if not project:
        connection.close()
        return jsonify({
            "success": False,
            "message": "Project not found."
        }), 404

    cursor.execute("""
        UPDATE projects
        SET project_name = ?,
            owner_name = ?,
            plot_type = ?,
            floors = ?,
            construction_quality = ?,
            land_width = ?,
            land_length = ?
        WHERE id = ?
    """, (
        project_name,
        owner_name,
        plot_type,
        floors,
        construction_quality,
        land_width,
        land_length,
        project_id
    ))

    update_project_area_and_cost(cursor, project_id)

    connection.commit()
    connection.close()

    return jsonify({
        "success": True,
        "message": "Project updated successfully."
    })


@app.route("/api/projects/<int:project_id>", methods=["DELETE"])
def delete_project(project_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM furniture
        WHERE project_id = ?
    """, (project_id,))

    cursor.execute("""
        DELETE FROM rooms
        WHERE project_id = ?
    """, (project_id,))

    cursor.execute("""
        DELETE FROM projects
        WHERE id = ?
    """, (project_id,))

    connection.commit()
    connection.close()

    return jsonify({
        "success": True,
        "message": "Project deleted successfully."
    })


@app.route("/api/projects/<int:project_id>/rooms", methods=["POST"])
def add_room(project_id):
    data = request.get_json()

    room_type = data.get("room_type")
    width = data.get("width")
    length = data.get("length")
    position_x = data.get("position_x", 0)
    position_y = data.get("position_y", 0)
    floor_number = data.get("floor_number", 1)

    if not room_type or not width or not length:
        return jsonify({
            "success": False,
            "message": "Room type, width and length are required."
        }), 400

    area = float(width) * float(length)

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id FROM projects
        WHERE id = ?
    """, (project_id,))

    project = cursor.fetchone()

    if not project:
        connection.close()
        return jsonify({
            "success": False,
            "message": "Project not found."
        }), 404

    cursor.execute("""
        INSERT INTO rooms (
            project_id,
            room_type,
            width,
            length,
            area,
            position_x,
            position_y,
            floor_number
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        project_id,
        room_type,
        width,
        length,
        area,
        position_x,
        position_y,
        floor_number
    ))

    room_id = cursor.lastrowid

    update_project_area_and_cost(cursor, project_id)

    connection.commit()
    connection.close()

    return jsonify({
        "success": True,
        "message": "Room added successfully.",
        "room_id": room_id,
        "area": area
    }), 201


@app.route("/api/rooms/<int:room_id>", methods=["PUT"])
def update_room(room_id):
    data = request.get_json()

    room_type = data.get("room_type")
    width = data.get("width")
    length = data.get("length")
    position_x = data.get("position_x", 0)
    position_y = data.get("position_y", 0)
    floor_number = data.get("floor_number", 1)

    if not room_type or not width or not length:
        return jsonify({
            "success": False,
            "message": "Room type, width and length are required."
        }), 400

    area = float(width) * float(length)

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT project_id FROM rooms
        WHERE id = ?
    """, (room_id,))

    room = cursor.fetchone()

    if not room:
        connection.close()
        return jsonify({
            "success": False,
            "message": "Room not found."
        }), 404

    project_id = room["project_id"]

    cursor.execute("""
        UPDATE rooms
        SET room_type = ?,
            width = ?,
            length = ?,
            area = ?,
            position_x = ?,
            position_y = ?,
            floor_number = ?
        WHERE id = ?
    """, (
        room_type,
        width,
        length,
        area,
        position_x,
        position_y,
        floor_number,
        room_id
    ))

    update_project_area_and_cost(cursor, project_id)

    connection.commit()
    connection.close()

    return jsonify({
        "success": True,
        "message": "Room updated successfully."
    })


@app.route("/api/rooms/<int:room_id>", methods=["DELETE"])
def delete_room(room_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT project_id FROM rooms
        WHERE id = ?
    """, (room_id,))

    room = cursor.fetchone()

    if not room:
        connection.close()
        return jsonify({
            "success": False,
            "message": "Room not found."
        }), 404

    project_id = room["project_id"]

    cursor.execute("""
        DELETE FROM furniture
        WHERE room_id = ?
    """, (room_id,))

    cursor.execute("""
        DELETE FROM rooms
        WHERE id = ?
    """, (room_id,))

    update_project_area_and_cost(cursor, project_id)

    connection.commit()
    connection.close()

    return jsonify({
        "success": True,
        "message": "Room deleted successfully."
    })


@app.route("/api/projects/<int:project_id>/rooms", methods=["PUT"])
def bulk_save_rooms(project_id):
    data = request.get_json()
    rooms = data.get("rooms", [])

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT id FROM projects WHERE id = ?", (project_id,))
    if not cursor.fetchone():
        connection.close()
        return jsonify({"success": False, "message": "Project not found."}), 404

    cursor.execute("DELETE FROM furniture WHERE project_id = ?", (project_id,))
    cursor.execute("DELETE FROM rooms WHERE project_id = ?", (project_id,))

    for room in rooms:
        cursor.execute("""
            INSERT INTO rooms (project_id, room_type, width, length, area, position_x, position_y, floor_number)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            project_id,
            room.get("room_type"),
            room.get("width"),
            room.get("length"),
            room.get("width", 0) * room.get("length", 0),
            room.get("posX", 0),
            room.get("posY", 0),
            room.get("floor_number", 1)
        ))

    update_project_area_and_cost(cursor, project_id)

    connection.commit()
    connection.close()

    return jsonify({"success": True, "message": "Rooms saved successfully."})


@app.route("/api/projects/<int:project_id>/furniture", methods=["POST"])
def add_furniture(project_id):
    data = request.get_json()

    furniture_name = data.get("furniture_name")
    room_id = data.get("room_id")
    position_x = data.get("position_x", 0)
    position_y = data.get("position_y", 0)

    if not furniture_name:
        return jsonify({
            "success": False,
            "message": "Furniture name is required."
        }), 400

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id FROM projects
        WHERE id = ?
    """, (project_id,))

    project = cursor.fetchone()

    if not project:
        connection.close()
        return jsonify({
            "success": False,
            "message": "Project not found."
        }), 404

    cursor.execute("""
        INSERT INTO furniture (
            project_id,
            room_id,
            furniture_name,
            position_x,
            position_y
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        project_id,
        room_id,
        furniture_name,
        position_x,
        position_y
    ))

    furniture_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return jsonify({
        "success": True,
        "message": "Furniture added successfully.",
        "furniture_id": furniture_id
    }), 201


@app.route("/api/furniture/<int:furniture_id>", methods=["PUT"])
def update_furniture(furniture_id):
    data = request.get_json()

    furniture_name = data.get("furniture_name")
    room_id = data.get("room_id")
    position_x = data.get("position_x", 0)
    position_y = data.get("position_y", 0)

    if not furniture_name:
        return jsonify({
            "success": False,
            "message": "Furniture name is required."
        }), 400

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id FROM furniture
        WHERE id = ?
    """, (furniture_id,))

    furniture = cursor.fetchone()

    if not furniture:
        connection.close()
        return jsonify({
            "success": False,
            "message": "Furniture not found."
        }), 404

    cursor.execute("""
        UPDATE furniture
        SET furniture_name = ?,
            room_id = ?,
            position_x = ?,
            position_y = ?
        WHERE id = ?
    """, (
        furniture_name,
        room_id,
        position_x,
        position_y,
        furniture_id
    ))

    connection.commit()
    connection.close()

    return jsonify({
        "success": True,
        "message": "Furniture updated successfully."
    })


@app.route("/api/furniture/<int:furniture_id>", methods=["DELETE"])
def delete_furniture(furniture_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id FROM furniture
        WHERE id = ?
    """, (furniture_id,))

    furniture = cursor.fetchone()

    if not furniture:
        connection.close()
        return jsonify({
            "success": False,
            "message": "Furniture not found."
        }), 404

    cursor.execute("""
        DELETE FROM furniture
        WHERE id = ?
    """, (furniture_id,))

    connection.commit()
    connection.close()

    return jsonify({
        "success": True,
        "message": "Furniture deleted successfully."
    })


@app.route("/api/projects/<int:project_id>/cost", methods=["GET"])
def calculate_project_cost(project_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT total_area, construction_quality, estimated_cost
        FROM projects
        WHERE id = ?
    """, (project_id,))

    project = cursor.fetchone()

    if not project:
        connection.close()
        return jsonify({
            "success": False,
            "message": "Project not found."
        }), 404

    total_area = project["total_area"]
    quality = project["construction_quality"]
    rate = QUALITY_RATES.get(quality, 2000)
    estimated_cost = total_area * rate

    connection.close()

    return jsonify({
        "success": True,
        "total_area": total_area,
        "construction_quality": quality,
        "rate_per_sqft": rate,
        "estimated_cost": estimated_cost
    })


def update_project_area_and_cost(cursor, project_id):
    cursor.execute("""
        SELECT SUM(area) AS total_area
        FROM rooms
        WHERE project_id = ?
    """, (project_id,))

    result = cursor.fetchone()
    total_area = result["total_area"] if result["total_area"] else 0

    cursor.execute("""
        SELECT construction_quality
        FROM projects
        WHERE id = ?
    """, (project_id,))

    project = cursor.fetchone()
    quality = project["construction_quality"]

    rate = QUALITY_RATES.get(quality, 2000)
    estimated_cost = total_area * rate

    cursor.execute("""
        UPDATE projects
        SET total_area = ?,
            estimated_cost = ?
        WHERE id = ?
    """, (
        total_area,
        estimated_cost,
        project_id
    ))


if __name__ == "__main__":
    create_tables()
    app.run(debug=True, port=5001)
