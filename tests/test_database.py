import database


def make_db(tmp_path):
    """Create a fresh database with the sample rows, in a folder only this test uses."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert len(database.all_bookings(db_file)) == 6
    assert len(database.query_all(db_file, "SELECT * FROM classes")) == 6


def test_find_booking_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_booking(db_file, "K500")["member"] == "Sam Ortiz"
    assert database.find_booking(db_file, "K50") is None
    assert database.find_booking(db_file, "k500") is None


def test_sql_in_a_booking_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_booking(db_file, "K500' OR '1'='1") is None
    assert len(database.all_bookings(db_file)) == 6


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)
    assert database.add_change_request(db_file, "K501", "C10") == 1
    assert database.add_change_request(db_file, "K502", "C10") == 2
    waiting = database.waiting_requests(db_file)
    assert [request["number"] for request in waiting] == [1, 2]
    assert database.find_booking(db_file, "K501")["class_id"] == "C11"


def test_approve_changes_the_class_once(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "K501", "C10")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    assert database.find_booking(db_file, "K501")["class_id"] == "C10"
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "K501", "C10")
    assert database.reject_request(db_file, 1) == "Request 1 rejected."
    assert database.find_booking(db_file, "K501")["class_id"] == "C11"
    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."
    assert database.find_booking(db_file, "K501")["class_id"] == "C11"


def test_classes_on_day_ignores_capital_letters(tmp_path):
    db_file = make_db(tmp_path)
    classes = database.classes_on_day(db_file, "monday")
    assert [item["name"] for item in classes] == ["Cycle"]


def test_status_report_counts_bookings(tmp_path):
    db_file = make_db(tmp_path)
    report = database.status_report(db_file)
    assert report == [
        {"status": "booked", "bookings": 5},
        {"status": "cancelled", "bookings": 1},
    ]


def test_set_spots_left_changes_the_chosen_class(tmp_path):
    db_file = make_db(tmp_path)
    database.set_spots_left(db_file, "C11", 3)
    assert database.find_class(db_file, "C11")["spots_left"] == 3


def test_set_spots_left_leaves_other_classes_alone(tmp_path):
    db_file = make_db(tmp_path)
    database.set_spots_left(db_file, "C11", 3)
    assert database.find_class(db_file, "C10")["spots_left"] == 4
    assert database.find_class(db_file, "C12")["spots_left"] == 8


def test_class_ids_lists_every_class(tmp_path):
    db_file = make_db(tmp_path)
    assert database.class_ids(db_file) == ["C10", "C11", "C12", "C13", "C14", "C15"]
