# Q4 - Time taken to see a change in order status

import json
from itertools import cycle
from time import time

from locust import HttpUser, constant_pacing, task

order_ids = cycle(range(1, 51))


class Customer(HttpUser):
    abstract = True
    wait_time = constant_pacing(2)

    def on_start(self):
        self.order_id = next(order_ids)
        self.version = None

    def check_status(self, order: dict):
        version = order["version"]
        if self.version is not None and version != self.version:
            delay = (time() - order["changed"]) * 1000
            error = None
            if version != self.version + 1:
                error = ValueError("Missed a status change")
            elif delay > 3000:
                error = ValueError("Update took more than 3 seconds")
            self.environment.events.request.fire(
                request_type="UPDATE", name=self.path, response_time=delay,
                response_length=0, exception=error
            )
        self.version = version


class Polling(Customer):
    path = "/status"

    @task
    def check_order(self):
        response = self.client.get(self.path, params={"order_id": self.order_id}, name=self.path)
        if response.ok:
            self.check_status(response.json())


class Streaming(Customer):
    path = "/stream"

    @task
    def follow_order(self):
        response = self.client.get(self.path, params={"order_id": self.order_id},
                                   name=self.path, stream=True)
        try:
            if response.ok:
                for line in response.iter_lines(chunk_size=1):
                    if line.startswith(b"data: "):
                        self.check_status(json.loads(line[6:]))
        finally:
            response.close()
