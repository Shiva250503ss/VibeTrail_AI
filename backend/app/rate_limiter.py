import time
from datetime import datetime, timedelta
from typing import Dict, Optional


class RateLimiter:
    def __init__(self, requests_per_hour: int = 50):
        self.requests_per_hour = requests_per_hour
        self.requests: Dict[str, datetime] = {}
        self.reset_time: Optional[datetime] = None

    def can_make_request(self) -> bool:
        now = datetime.now()

        # Clear old requests
        if self.reset_time and now >= self.reset_time:
            self.requests.clear()
            self.reset_time = now + timedelta(hours=1)
        elif not self.reset_time:
            self.reset_time = now + timedelta(hours=1)

        # Count requests in the current window
        current_requests = len(self.requests)

        return current_requests < self.requests_per_hour

    def add_request(self) -> None:
        now = datetime.now()
        request_id = str(time.time())
        self.requests[request_id] = now

    def time_until_reset(self) -> Optional[timedelta]:
        if self.reset_time:
            return self.reset_time - datetime.now()
        return None
