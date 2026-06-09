from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Course(db.Model):
    __tablename__ = 'courses'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    timetable_entries = db.relationship('Timetable', backref='course', lazy=True)

    def __repr__(self):
        return f'<Course {self.name}>'


class Instructor(db.Model):
    __tablename__ = 'instructors'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    availability = db.Column(db.String(200), nullable=False)
    timetable_entries = db.relationship('Timetable', backref='instructor', lazy=True)

    def __repr__(self):
        return f'<Instructor {self.name}>'


class Room(db.Model):
    __tablename__ = 'rooms'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    timetable_entries = db.relationship('Timetable', backref='room', lazy=True)

    def __repr__(self):
        return f'<Room {self.name}>'


class Timetable(db.Model):
    __tablename__ = 'timetable'
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    instructor_id = db.Column(db.Integer, db.ForeignKey('instructors.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'), nullable=False)
    timeslot = db.Column(db.String(100), nullable=False)

    def __repr__(self):
        return f'<Timetable entry {self.id}>'