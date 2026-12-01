import database
from tools import FitnessTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return FitnessTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_look_up_booking_finds_the_id_in_a_sentence(tmp_path):
    tools = make_tools(tmp_path)
    sentence = "Am I booked? My booking is K501."
    reply = tools.run("look_up_booking", {"booking_id": sentence}, customer(sentence))
    assert "Booking K501 is booked" in reply
    assert "Yoga" in reply


def test_unknown_booking_id_is_not_found(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_booking", {"booking_id": "K999"}, customer("is K999 ok?")
    )
    assert "No booking with that ID" in reply


def test_classes_on_finds_the_day_in_a_sentence(tmp_path):
    tools = make_tools(tmp_path)
    sentence = "Which classes are on Monday?"
    reply = tools.run("classes_on", {"day": sentence}, customer(sentence))
    assert "Cycle" in reply


def test_change_tool_files_a_request_that_waits(tmp_path):
    tools = make_tools(tmp_path)
    said = customer("Can you move booking K501 to class C10?")
    arguments = {"booking_id": "K501", "new_class_id": "C10"}
    reply = tools.run("request_booking_move", arguments, said)
    assert "Request 1" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1
    assert database.find_booking(tools.db_file, "K501")["class_id"] == "C11"


def test_change_tool_needs_both_ids_from_the_customer(tmp_path):
    tools = make_tools(tmp_path)
    said = customer("Please move me to C10")
    arguments = {"booking_id": "K501", "new_class_id": "C10"}
    reply = tools.run("request_booking_move", arguments, said)
    assert "has not given that booking ID" in reply
    assert database.waiting_requests(tools.db_file) == []


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("delete_everything", {}, customer("hello"))
    assert reply == "There is no tool named delete_everything."


def test_missing_value_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_booking", {}, customer("Where is my booking?"))
    assert "missing" in reply


def test_value_the_customer_never_typed_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_booking", {"booking_id": "K500"}, customer("Am I in?"))
    assert "has not given that booking ID" in reply


def test_check_request_reports_the_decision(tmp_path):
    tools = make_tools(tmp_path)
    database.add_change_request(tools.db_file, "K501", "C10")
    said = customer("What happened to request 1?")
    assert "waiting for staff" in tools.run("check_request", {"number": "1"}, said)
    database.approve_request(tools.db_file, 1)
    assert "was approved" in tools.run("check_request", {"number": "1"}, said)
