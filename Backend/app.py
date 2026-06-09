from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, Course, Instructor, Room, Timetable
import os

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(BASE_DIR, 'timetable.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()


# ── Courses ────────────────────────────────────────────────────────────────────

@app.route('/course', methods=['POST'])
def add_course():
    data = request.get_json()
    if not data or not data.get('course_name') or not data.get('duration'):
        return jsonify({'error': 'course_name and duration are required'}), 400
    course = Course(name=data['course_name'], duration=data['duration'])
    db.session.add(course)
    db.session.commit()
    return jsonify({'message': 'Course added', 'id': course.id}), 201


@app.route('/courses', methods=['GET'])
def get_courses():
    courses = Course.query.all()
    return jsonify([{'id': c.id, 'name': c.name, 'duration': c.duration} for c in courses])


@app.route('/course/<int:course_id>', methods=['DELETE'])
def delete_course(course_id):
    course = Course.query.get_or_404(course_id)
    db.session.delete(course)
    db.session.commit()
    return jsonify({'message': 'Course deleted'})


# ── Instructors ────────────────────────────────────────────────────────────────

@app.route('/instructor', methods=['POST'])
def add_instructor():
    data = request.get_json()
    if not data or not data.get('name') or not data.get('availability'):
        return jsonify({'error': 'name and availability are required'}), 400
    instructor = Instructor(name=data['name'], availability=data['availability'])
    db.session.add(instructor)
    db.session.commit()
    return jsonify({'message': 'Instructor added', 'id': instructor.id}), 201


@app.route('/instructors', methods=['GET'])
def get_instructors():
    instructors = Instructor.query.all()
    return jsonify([{'id': i.id, 'name': i.name, 'availability': i.availability} for i in instructors])


@app.route('/instructor/<int:instructor_id>', methods=['DELETE'])
def delete_instructor(instructor_id):
    instructor = Instructor.query.get_or_404(instructor_id)
    db.session.delete(instructor)
    db.session.commit()
    return jsonify({'message': 'Instructor deleted'})


# ── Rooms ──────────────────────────────────────────────────────────────────────

@app.route('/room', methods=['POST'])
def add_room():
    data = request.get_json()
    if not data or not data.get('room_name') or not data.get('capacity'):
        return jsonify({'error': 'room_name and capacity are required'}), 400
    room = Room(name=data['room_name'], capacity=data['capacity'])
    db.session.add(room)
    db.session.commit()
    return jsonify({'message': 'Room added', 'id': room.id}), 201


@app.route('/rooms', methods=['GET'])
def get_rooms():
    rooms = Room.query.all()
    return jsonify([{'id': r.id, 'name': r.name, 'capacity': r.capacity} for r in rooms])


@app.route('/room/<int:room_id>', methods=['DELETE'])
def delete_room(room_id):
    room = Room.query.get_or_404(room_id)
    db.session.delete(room)
    db.session.commit()
    return jsonify({'message': 'Room deleted'})


# ── Timetable ──────────────────────────────────────────────────────────────────

@app.route('/generate_timetable', methods=['POST'])
def generate_timetable():
    data = request.get_json()
    required = ['course_id', 'instructor_id', 'room_id', 'timeslot']
    if not data or not all(data.get(k) for k in required):
        return jsonify({'error': 'course_id, instructor_id, room_id, and timeslot are required'}), 400

    # Conflict checks
    instructor_conflict = Timetable.query.filter_by(
        instructor_id=data['instructor_id'], timeslot=data['timeslot']
    ).first()
    if instructor_conflict:
        return jsonify({'error': 'Instructor is already booked at this timeslot'}), 409

    room_conflict = Timetable.query.filter_by(
        room_id=data['room_id'], timeslot=data['timeslot']
    ).first()
    if room_conflict:
        return jsonify({'error': 'Room is already booked at this timeslot'}), 409

    entry = Timetable(
        course_id=data['course_id'],
        instructor_id=data['instructor_id'],
        room_id=data['room_id'],
        timeslot=data['timeslot']
    )
    db.session.add(entry)
    db.session.commit()
    return jsonify({'message': 'Timetable entry created', 'id': entry.id}), 201


@app.route('/timetable', methods=['GET'])
def get_timetable():
    entries = Timetable.query.all()
    result = []
    for e in entries:
        result.append({
            'id': e.id,
            'course_id': e.course_id,
            'course_name': e.course.name if e.course else None,
            'instructor_id': e.instructor_id,
            'instructor_name': e.instructor.name if e.instructor else None,
            'room_id': e.room_id,
            'room_name': e.room.name if e.room else None,
            'timeslot': e.timeslot
        })
    return jsonify(result)


@app.route('/timetable/<int:entry_id>', methods=['DELETE'])
def delete_timetable_entry(entry_id):
    entry = Timetable.query.get_or_404(entry_id)
    db.session.delete(entry)
    db.session.commit()
    return jsonify({'message': 'Entry deleted'})


if __name__ == '__main__':
    app.run(debug=False, port=5000)