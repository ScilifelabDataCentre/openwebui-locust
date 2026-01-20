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
        report_prefix="locust-report-llm-biochatter-med-exam",
        enabled=getattr(opts, "create_report", True),
        reports_dir="reports",
        model=model,
    )

    if path:
        print(f"[locust] Report written: {path}")
    else:
        print("[locust] Report creation disabled")


class BioMedExamModelUser(HttpUser):
    """The main purpose of this test user is to test LLM models.
    This user type simulates a person studying for a medical exam.
    Use the tags filter to test one model at a time.
    """

    wait_time = between(5, 6)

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

    def _send_prompt(
        self,
        test_name: str,
        system_prompt: str,
        user_prompt: str,
        expected: str = "",
    ) -> None:
        if system_prompt:
            payload = self._format_data(system_prompt + " " + user_prompt)
        else:
            payload = self._format_data(user_prompt)

        with self.client.post(
            "/api/chat/completions",
            name=test_name,
            json=payload,
            headers=self._get_headers(),
            catch_response=True,
        ) as response:
            logger.debug(f"TEST {test_name}, Expected={expected}, Actual={response.text}")
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Failed: {response.status_code}")

    @tag("api", "chat", "bool", "biochemistry")
    @task()
    def medexam_001(self):
        test_name = "CHAT-MEDEXAM-001"
        system_prompt = "You will receive a question and you should answer it with only using the word 'yes' or 'no'"
        user_prompt = """Is this true? The tendency to thrombosis (thrombophilia) is in many cases genetically "
            determined. Missense mutations in the gene for factor V can be the cause of familial thrombophilia. Due to 
            such mutations, the activated factor V (Va) is less efficiently inactivated by an activated protein C and
            is therefore particularly stable."""
        expected = "yes"

        self._send_prompt(test_name, system_prompt, user_prompt, expected)

    @tag("api", "chat", "no-system-prompt", "math")
    @task()
    def medexam_002(self):
        test_name = "CHAT-MEDEXAM-002"
        user_prompt = """A hollow organ of a patient contains 0.5 kg of liquid whose (mass) density is approximately 
            the same as that of water. What is the approximate volume of this hollow organ? (A) 500 mm3 (B) 500 cm3 
            (C) 0,05 m3 (D) 0,5 m3 (E) 50 m3"""
        expected = "b"

        self._send_prompt(test_name, None, user_prompt, expected)

    @tag("api", "chat", "no-system-prompt", "physiology")
    @task()
    def medexam_003(self):
        test_name = "CHAT-MEDEXAM-003"
        user_prompt = """Which of these cells is most likely to release interleukin-2 after activation? B lymphocyte 
            eosinophil granulocyte (C) mast cell (D) neutrophil granulocyte (E) T helper cell type 1 (TH1 cell)"""
        expected = "e"

        self._send_prompt(test_name, None, user_prompt, expected)

    @tag("api", "chat", "no-system-prompt", "physiology")
    @task()
    def medexam_004(self):
        test_name = "CHAT-MEDEXAM-004"
        user_prompt = """Immunoglobulins (Ig) are categorised into different classes. Which statement about the 
        structure or occurrence of the Ig classes is generally correct? (A) The affiliation to the Ig class depends 
        mainly on the structure of the light chain of an Ig. (B) The secreted Ig of all Ig classes are monomeric 
        molecules.(C) IgG is the predominant Ig in oral saliva. (D) IgM is the predominant Ig in blood serum. 
        (E) Mature, naive B lymphocytes have membrane-bound IgM and IgD."""
        expected = "e"

        self._send_prompt(test_name, None, user_prompt, expected)

    @tag("api", "chat", "bool", "physiology")
    @task()
    def medexam_005(self):
        test_name = "CHAT-MEDEXAM-005"
        system_prompt = "You will receive a question and you should answer it with only using the word 'yes' or 'no'"
        user_prompt = """Is the apparent viscosity of the blood with a normal haematocrit (and under otherwise 
        identical conditions) typically lower with a vessel diameter of around 8 μm than with a vessel diameter of 4 
        μm?"""
        expected = "yes"

        self._send_prompt(test_name, system_prompt, user_prompt, expected)

    def on_start(self):
        self.client.verify = False  # Don't to check if certificate is valid
        self.model = self.environment.parsed_options.llm_model
        logger.info(f"ONSTART new user of type BasicModelUser. Using LLM model {self.model}")
