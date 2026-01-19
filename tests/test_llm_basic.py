"""Locust test file to test various LLM models in Ollama."""

import logging
import os
import warnings

from dotenv import load_dotenv
from locust import HttpUser, between, events, tag, task

import common.cli_args  # noqa: F401  (registers common args)
from common.utils import write_locust_html_report

load_dotenv()

logger = logging.getLogger(__name__)

warnings.filterwarnings("ignore")


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    opts = environment.parsed_options
    model = getattr(environment.parsed_options, "llm_model", "unknown")

    path = write_locust_html_report(
        environment=environment,
        report_prefix="locust-report-llm-basic",
        enabled=getattr(opts, "create_report", True),
        reports_dir="reports",
        model=model,
    )

    if path:
        print(f"[locust] Report written: {path}")
    else:
        print("[locust] Report creation disabled")


class BasicModelUser(HttpUser):
    """The main purpose of this test user is to test LLM models.
    Use the tags filter to test one model at a time.
    """

    wait_time = between(2, 4)

    # TODO: also consider seed, context length, etc
    temperature = os.getenv("DEFAULT_TEMPERATURE")

    def _get_headers(self):
        bearer_token = os.getenv("WEBUI_TOKEN")
        return {
            "Authorization": f"Bearer {bearer_token}",
            "Content-Type": "application/json",  # Optional, adjust as needed
        }

    def _format_data(self, content: str) -> dict:
        data = {
            "messages": [{"role": "user", "content": content}],
            "model": self.model,
            "temperature": self.temperature,
        }
        return data

    @tag("api", "chat")
    @task()
    def post_basic_health(self):
        """Makes a very simple post prompt to the model."""
        _test_name = "CHAT-BASIC-HEALTH"
        user_prompt = "Respond with the word HEALTHY"
        payload = self._format_data(user_prompt)

        with self.client.post(
            "/api/chat/completions",
            name=_test_name,
            json=payload,
            headers=self._get_headers(),
            catch_response=True,
        ) as response:
            logger.debug(response.text)
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Failed: {response.status_code}")

    def on_start(self):
        self.client.verify = False  # Don't to check if certificate is valid
        self.model = self.environment.parsed_options.llm_model
        logger.info(f"ONSTART new user of type BasicModelUser. Using LLM model {self.model}")
