from dataclasses import dataclass, field
from time import monotonic
from secrets import token_urlsafe

# 仅用于本地开发：静态用户和对话权限。
ACCESS = {"alice": {"general", "art"}, "bob": {"general"}}
CONVOS = {"general": "General", "art": "Art"}


@dataclass
class State:
    tickets: dict[str, tuple[str, float]] = field(default_factory=dict)
    messages: dict[str, list[dict]] = field(default_factory=dict)
    dedup: dict[tuple[str, str], dict] = field(default_factory=dict)

    def issue_ticket(self, user_id: str) -> str:
        now = monotonic()
        self.tickets = {k: v for k, v in self.tickets.items() if v[1] > now}
        ticket = token_urlsafe(32)
        self.tickets[ticket] = (user_id, now + 30)
        return ticket

    def consume_ticket(self, ticket: str) -> str | None:
        record = self.tickets.pop(ticket, None)
        if record and record[1] > monotonic():
            return record[0]
        return None
