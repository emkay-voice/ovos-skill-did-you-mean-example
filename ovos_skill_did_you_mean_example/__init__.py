# Did you mean …? – made with Emkay Blocks (https://blocks.emkay.ai).
# The blocks are in blocks.json in the repository; open it in Emkay Blocks to change them.
from ovos_bus_client.session import SessionManager
from ovos_workshop.decorators import fallback_handler
from ovos_workshop.skills.fallback import FallbackSkill


def _face_expression(skill, name, seconds):
    """An expression on Emkay's face for a moment – happy, laughing, a wink … (ovos.face.expression). Inside *Emkay does these expressions* it is one of the steps."""
    from ovos_bus_client.message import Message
    step = {"name": name, "seconds": max(0.3, min(30.0, float(seconds or 2)))}
    building = getattr(skill, "_face_steps_building", None)
    if building is not None:
        building.append(step)
    else:
        skill.bus.emit(Message("ovos.face.expression", step))


class DidYouMeanSkill(FallbackSkill):
    def can_answer(self, message):
        """Asked before the fallbacks run: is this sentence one for us?"""
        return getattr(self, "_answers_anything", False) or any(self._said(message, words) for words in ["nobody_understood_1", "nobody_understood_2"])

    def _said(self, message, words):
        """Was one of the words (a .voc file) in what was said? None: anything."""
        if words is None:
            return True
        lang = SessionManager.get(message).lang or self.lang
        said = message.data.get("utterances") or [message.data.get("utterance", "")]
        return any(self.voc_match(s, words, lang=lang) for s in said)

    @fallback_handler(priority=80)
    def handle_not_understood_1(self, message):
        """Nobody understood: True when it was ours, False lets the next fallback try."""
        if not self._said(message, "nobody_understood_1"):
            return False
        _face_expression(self, "pondering", 2)
        self.speak_dialog("say_1")
        return True

    @fallback_handler(priority=80)
    def handle_not_understood_2(self, message):
        """Nobody understood: True when it was ours, False lets the next fallback try."""
        if not self._said(message, "nobody_understood_2"):
            return False
        _face_expression(self, "pondering", 2)
        self.speak_dialog("say_2")
        return True
