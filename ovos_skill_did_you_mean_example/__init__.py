# Did you mean …? – made with Emkay Blocks (https://blocks.emkay.ai).
# The blocks are in blocks.json in the repository; open it in Emkay Blocks to change them.
from ovos_bus_client.session import SessionManager
from ovos_workshop.decorators import fallback_handler
from ovos_workshop.skills.fallback import FallbackSkill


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
        self.speak_dialog("say_1")
        return True

    @fallback_handler(priority=80)
    def handle_not_understood_2(self, message):
        """Nobody understood: True when it was ours, False lets the next fallback try."""
        if not self._said(message, "nobody_understood_2"):
            return False
        self.speak_dialog("say_2")
        return True
