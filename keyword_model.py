# keyword_model.py
# Author: Farah Fabre


class KeywordModel:
    """A stand-in model that decides with keyword rules. It needs no AI."""

    def decide(self, instructions, history, tools):
        """Return a reply or a tool request, based on the last message."""
        last = history[-1]
        if last["role"] == "tool":
            return {"text": last["content"]}
        text = last["content"].lower()
        if "booking" in text:
            arguments = {"booking_id": last["content"]}
            return {"tool": "look_up_booking", "arguments": arguments}
        if "class" in text:
            return {"tool": "classes_on", "arguments": {"day": last["content"]}}
        if "hello" in text:
            return {"text": "Hello! How can I help you today?"}
        return {
            "text": "I'm not sure how to help with that. "
            "I can check a booking or a day's classes."
        }
