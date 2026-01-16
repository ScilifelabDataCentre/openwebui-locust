"""Locust test file to test Open WebUI."""

import os
from dotenv import load_dotenv

import logging
import warnings

from locust import HttpUser, between, events, tag, task

import common.cli_args  # noqa: F401  (registers common args)
from common.utils import write_locust_html_report

load_dotenv()

logger = logging.getLogger(__name__)

warnings.filterwarnings("ignore")


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    opts = environment.parsed_options

    path = write_locust_html_report(
        environment=environment,
        report_prefix="locust-report-api",
        enabled=getattr(opts, "create_report", True),
        reports_dir="reports",
    )

    if path:
        print(f"[locust] Report written: {path}")
    else:
        print("[locust] Report creation disabled")


class ApiClientUser(HttpUser):
    """The main purpose of this test user is to test the API endpoints.
    """

    wait_time = between(2, 4)

    @tag('api', 'health')
    @task()
    def get_health(self):
        self.client.get("/health")

    @tag('api')
    @task()
    def get_models_list(self):

        bearer_token = os.getenv("WEBUI_TOKEN")

        headers = {
            "Authorization": f"Bearer {bearer_token}",
            "Content-Type": "application/json",  # Optional, adjust as needed
        }

        with self.client.get("/api/models", headers=headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Failed: {response.status_code}")


    def on_start(self):
        self.client.verify = False  # Don't to check if certificate is valid
        logger.info("ONSTART new user of type ApiClientUser")
