from locust import events


def _has_option(parser, option_string: str) -> bool:
    return any(option_string in action.option_strings for action in parser._actions)


@events.init_command_line_parser.add_listener
def add_common_args(parser):
    if not _has_option(parser, "--create-report"):
        parser.add_argument(
            "--create-report",
            default=True,
            help="Create HTML report when test stops",
        )

    if not _has_option(parser, "--llm-model"):
        parser.add_argument(
            "--llm-model",
            type=str,
            default="unknown",
            help="Model name used in report filename, e.g. mistral-nemo:latest",
        )
