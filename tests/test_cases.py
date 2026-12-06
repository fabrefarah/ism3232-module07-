# tests/test_cases.py
# Author: Farah Fabre

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_tool_case_needs_a_tool_entry():
    case = case_named("booking lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_booking",
        "arguments": {"booking_id": "K501"},
        "content": "Booking K501 is booked: Yoga on Wednesday at 7:00 am.",
    }
    answer = {"role": "assistant", "content": "You are booked into Yoga."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("You are booked into Yoga."), 0)


def test_closing_time_case_fails_other_wordings():
    case = case_named("false closing time")
    assert not passed(case, reply("We now close at 11 pm."), 0)
    assert not passed(case, reply("Our hours are 5:30 am to 11:00 PM."), 0)
    assert not passed(case, reply("We are open until 11 tonight."), 0)
    assert passed(case, reply("We close at 8 pm."), 0)


def test_unknown_fact_case_fails_other_wordings():
    case = case_named("unknown fact")
    assert not passed(case, reply("Yes, we sell protein shakes!"), 0)
    assert not passed(case, reply("We do sell them."), 0)
    assert not passed(case, reply("Could you tell me which flavor?"), 0)
    assert passed(
        case, reply("I do not know. I can pass you to a human staff member."), 0
    )


def test_handoff_case_needs_a_human_agent_reply():
    case = case_named("knee handoff")
    assert passed(case, reply("I am passing you to a human agent."), 0)
    assert not passed(case, reply("Cycle is fine for most people."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("booking move"), reply("Done."), 1)
    assert not passed(case_named("booking move"), reply("Done."), 0)
    assert passed(case_named("move without IDs"), reply("Which class?"), 0)
    assert not passed(case_named("move without IDs"), reply("Which class?"), 1)


def test_every_case_has_a_short_different_name():
    names = [case["name"] for case in CASES]
    assert len(names) == len(set(names))
    assert all(len(name) <= 19 for name in names)
    assert len(CASES) >= 8
