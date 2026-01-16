"""Locust test file to test Open WebUI."""

import os
import logging
import warnings

from locust import HttpUser, between, events, tag, task

import common.cli_args  # noqa: F401  (registers common args)
from common.utils import write_locust_html_report

logger = logging.getLogger(__name__)

warnings.filterwarnings("ignore")


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    opts = environment.parsed_options

    path = write_locust_html_report(
        environment=environment,
        report_prefix="locust-report-web",
        enabled=getattr(opts, "create_report", True),
        reports_dir="reports",
    )

    if path:
        print(f"[locust] Report written: {path}")
    else:
        print("[locust] Report creation disabled")



class WebUser(HttpUser):
    """The main purpose of this test user is to test the web pages.
    """

    wait_time = between(1, 2)

    @tag('web')
    @task(4)
    def browse_homepage(self):
        self.client.get("/")

    @tag('web')
    @task
    def browse_workspace_models(self):
        self.client.get("/workspace/models")

    @tag('web')
    @task
    def browse_notes(self):
        self.client.get("/notes")

    def on_start(self):
        self.client.verify = False  # Don't to check if certificate is valid
