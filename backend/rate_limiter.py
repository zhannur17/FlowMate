
import os

from collections import deque
from threading import Lock
from time import monotonic

from fastapi import HTTPException


RATE_LIMIT = int(os.getenv("AI_RATE_LIMIT", "20"))
GLOBAL_LIMIT = int(os.getenv("AI_GLOBAL_LIMIT", "60"))
TIME_WINDOW = 60

requests_by_ip = {}
global_requests = deque()
lock = Lock()


def check_rate_limit(ip: str):

    now = monotonic()

    with lock:

        for key in list(requests_by_ip):
            queue = requests_by_ip[key]

            while queue and now - queue[0] >= TIME_WINDOW:
                queue.popleft()

            if not queue:
                del requests_by_ip[key]

        while (
            global_requests
            and now - global_requests[0] >= TIME_WINDOW
        ):
            global_requests.popleft()

        queue = requests_by_ip.setdefault(ip, deque())

        if (
            len(queue) >= RATE_LIMIT
            or len(global_requests) >= GLOBAL_LIMIT
        ):
            raise HTTPException(
                status_code=429,
                detail="Too many AI requests. Please try again later."
            )

        queue.append(now)
        global_requests.append(now)
