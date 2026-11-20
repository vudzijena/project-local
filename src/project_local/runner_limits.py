"""Runner limits that are easy to test without starting the HTTP server.

RunCap: the request cap counts requests made in THIS run of the runner, not every request ever stored
in requests.json. Before this, the cap compared the lifetime total with 1000, so once 1000 requests had
been stored every later request got HTTP 429 until the state was reset.
"""

REQUEST_CAP = 1000


class RunCap:
    def __init__(self, stored_at_start, limit=REQUEST_CAP):
        self.start = int(stored_at_start)
        self.limit = int(limit)

    def used(self, stored_now):
        return max(0, int(stored_now) - self.start)

    def allow(self, stored_now):
        return self.used(stored_now) < self.limit
