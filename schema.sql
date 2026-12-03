CREATE TABLE IF NOT EXISTS classes (
    class_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    day TEXT NOT NULL,
    time TEXT NOT NULL,
    spots_left INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS bookings (
    booking_id TEXT PRIMARY KEY,
    member TEXT NOT NULL,
    class_id TEXT NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS change_requests (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id TEXT NOT NULL,
    new_class_id TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);

INSERT OR IGNORE INTO classes (class_id, name, day, time, spots_left) VALUES
    ('C10', 'Cycle', 'Monday', '6:00 pm', 4),
    ('C11', 'Yoga', 'Wednesday', '7:00 am', 0),
    ('C12', 'HIIT', 'Tuesday', '6:30 am', 8),
    ('C13', 'Pilates', 'Thursday', '5:30 pm', 3),
    ('C14', 'Lagree', 'Friday', '6:00 pm', 6),
    ('C15', 'Barre', 'Saturday', '9:00 am', 5);

INSERT OR IGNORE INTO bookings (booking_id, member, class_id, status) VALUES
    ('K500', 'Sam Ortiz', 'C10', 'booked'),
    ('K501', 'Ava Kim', 'C11', 'booked'),
    ('K502', 'Noah Patel', 'C12', 'booked'),
    ('K503', 'Maya Chen', 'C13', 'booked'),
    ('K504', 'Liam Brooks', 'C14', 'cancelled'),
    ('K505', 'Zoe Rivera', 'C15', 'booked');

