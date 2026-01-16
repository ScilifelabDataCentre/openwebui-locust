# Load testing Open WebUI deployments

## Setup

```bash
pyenv virtualenv 3.12.2 locust-llm-3.12.2
pyenv local locust-llm-3.12.2

pip install locust==2.43.0
pip install python-dotenv

locust -V
```

Copy the .env.example as .env and edit as needed
```bash
cp .env.example .env
```

## Run tests

### Configuration options

Configure the Locust tests in the locust.conf file as needed

For options, see the [Locust docs](https://docs.locust.io/en/stable/configuration.html)

You can override all of the settings set in the configuration file by setting the same
on the command line. For example, to override the log level settings use --loglevel as in example:

    locust --headless -f ./tests/test_verify_setup.py --loglevel debug


### Verify setup of Locust

```bash
locust --headless -f ./tests/test_verify_setup.py --users 1 --run-time 10s
```
