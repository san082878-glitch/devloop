"""Base class for all DevLoop agents."""

import os
from anthropic import Anthropic
from rich.console import Console

console = Console()

class BaseAgent:
    """Shared foundation for all agents in the pipeline."""

    MODEL = "claude-opus-4-5"
    MAX_TOKENS = 4096

    def __init__(self, name: str, role_description: str, verbose: bool = False):
        self.name = name
        self.role_description = role_description
        self.verbose = verbose
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self._conversation_history = []

    def _call(self, user_message: str, system_override: str = None) -> str:
        """Make a single API call and return the text response."""
        system = system_override or self.role_description

        if self.verbose:
            console.print(f"\n[dim][{self.name}] Sending prompt ({len(user_message)} chars)[/dim]")

        response = self.client.messages.create(
            model=self.MODEL,
            max_tokens=self.MAX_TOKENS,
            system=system,
            messages=[{"role": "user", "content": user_message}]
        )
        return response.content[0].text

    def _chat(self, user_message: str) -> str:
        """Multi-turn chat using conversation history."""
        self._conversation_history.append({
            "role": "user",
            "content": user_message
        })

        response = self.client.messages.create(
            model=self.MODEL,
            max_tokens=self.MAX_TOKENS,
            system=self.role_description,
            messages=self._conversation_history
        )

        reply = response.content[0].text
        self._conversation_history.append({
            "role": "assistant",
            "content": reply
        })
        return reply

    def reset(self):
        """Clear conversation history."""
        self._conversation_history = []
