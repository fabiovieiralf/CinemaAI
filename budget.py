import json
import config


class Budget:
    def __init__(self):
        self.tokens_in = 0
        self.tokens_out = 0
        self.turns = 0

    @property
    def total_tokens(self):
        return self.tokens_in + self.tokens_out

    def can_continue(self, messages, tools=None):
        estimated = len(json.dumps(
            {"messages": messages, "tools": tools or []},
            ensure_ascii=False
        ).encode("utf-8")) + 256

        if self.turns >= config.MAX_TURNS:
            return False, "Maximum model turns reached."

        if estimated + config.MAX_OUTPUT_TOKENS > config.CONTEXT_WINDOW:
            return False, "Context window limit reached."

        if self.total_tokens + estimated + config.MAX_OUTPUT_TOKENS > config.TOKEN_BUDGET:
            return False, "Token budget limit reached."

        return True, ""

    def record(self, usage):
        self.turns += 1

        if usage:
            self.tokens_in += usage.prompt_tokens
            self.tokens_out += usage.completion_tokens

    def summary(self):
        return {
            "model_calls": self.turns,
            "tokens_in": self.tokens_in,
            "tokens_out": self.tokens_out,
            "total_tokens": self.total_tokens
        }
