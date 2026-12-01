import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import FitnessTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Nora", "Be friendly.", FitnessTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_booking", {"booking_id": "k501"}),
            {"text": "Yes, your booking k501 is still booked."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Am I booked? My booking is k501")
    expected = "Booking K501 is booked: Yoga on Wednesday at 7:00 am."
    assert bot.history[1]["content"] == expected


def test_made_up_class_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_booking_move", {"booking_id": "K501", "new_class_id": "C10"}
            ),
            {"text": "Which class would you like?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please move my booking K501")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_keyword_model_answers_when_ollama_is_off(tmp_path):
    bot = make_bot(tmp_path, FallbackModel(SilentModel(), KeywordModel()))
    reply = bot.respond("Which classes are on Monday?")
    assert "Cycle" in reply
