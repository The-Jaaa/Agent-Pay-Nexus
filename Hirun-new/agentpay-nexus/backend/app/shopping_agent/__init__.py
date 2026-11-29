"""Shopping Agent component (Jayalath J.H.P.H.K.).

    intent.py      reads a request with rules: words, synonyms, price limits, order, quantity, follow-ups, ranking
    llm_intent.py  optional AI reading with Claude, falling back to the rules
    service.py     the ShoppingAgent class (UML): conversation, search, refinement, AP2 mandate content and relay
    progress.py    the session timeline, including the bank's payment decisions
    stream.py      live progress over Server-Sent Events
    router.py      the /api/shopping HTTP endpoints
    ports.py       what the agent needs from the Merchant, Wallet and Audit components (connected in main.py)
"""
from .ports import Collaborators, connect
from .progress import add_progress, trace_for_checkout
from .router import router
from .service import AgentError, ShoppingAgent

__all__ = ["AgentError", "Collaborators", "ShoppingAgent", "add_progress", "connect", "router", "trace_for_checkout"]
