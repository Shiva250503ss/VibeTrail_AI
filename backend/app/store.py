# store.py
_store: dict[str, dict] = {}

def save_event(ctx: dict) -> str:
    """Save the event context in the memory and return a simple ID"""
    event_id = str(len(_store)+1)
    _store[event_id] = ctx
    return event_id

def get_event(event_id: str) -> dict | None:
    """Retreive a saved event by its ID"""
    return _store.get(event_id)