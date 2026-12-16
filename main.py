
import json
import logging
import time
import requests

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

# AI server details
API_URL = "http://127.0.0.1:8000/v1/chat/completions"

# Replace with the exact model name configured on the server
MODEL_NAME = "local-model"

# Connect timeout: 5 seconds
# Read timeout: 60 seconds
TIMEOUT = (5, 60)

MAX_RETRIES = 2

RETRYABLE_STATUS_CODES = [429, 500, 502, 503, 504]


def load_data(filename):
    """Read records from the JSON file."""
    try:
        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            logging.error("JSON data must contain a list of records.")
            return []

        return data

    except FileNotFoundError:
        logging.error("Input JSON file not found.")

    except json.JSONDecodeError:
        logging.error("Invalid JSON format.")

    except OSError as error:
        logging.error("Unable to read input file: %s", error)

    return []


def clean_record(record):
    """Clean and normalize one medical research record."""

    if not isinstance(record, dict):
        logging.warning("Skipping invalid record.")
        return None

    record_id = record.get("id", "Unknown ID")

    title = (
        record.get("ArticleTitle")
        or record.get("title")
        or "Title not provided"
    )

    abstract = (
        record.get("abstract_text")
        or record.get("Abstract")
    )

    if not isinstance(title, str):
        title = str(title)

    title = title.strip() or "Title not provided"

    if not isinstance(abstract, str) or not abstract.strip():
        logging.warning(
            "Skipping record %s: abstract is missing.",
            record_id
        )
        return None

    return {
        "id": str(record_id),
        "title": title,
        "abstract": abstract.strip()
    }


def summarize_record(record):
    """Send a study to the AI server and get a summary."""

    prompt = (
        "Summarize the clinical outcome of this study in one sentence.\n\n"
        f"Study title: {record['title']}\n"
        f"Abstract: {record['abstract']}"
    )

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.2,
        "max_tokens": 150
    }

    for attempt in range(MAX_RETRIES + 1):

        try:
            response = requests.post(
                API_URL,
                json=payload,
                timeout=TIMEOUT
            )

            response.raise_for_status()

            result = response.json()

            # Validate the overall response
            if not isinstance(result, dict):
                logging.error("Invalid API response format.")
                break

            # Validate choices
            choices = result.get("choices")

            if not isinstance(choices, list) or not choices:
                logging.error(
                    "API response does not contain valid choices."
                )
                break

            # Validate message
            message = choices[0].get("message")

            if not isinstance(message, dict):
                logging.error(
                    "API response does not contain a valid message."
                )
                break

            # Validate summary content
            summary = message.get("content")

            if not isinstance(summary, str) or not summary.strip():
                logging.error(
                    "API response contains an empty summary."
                )
                break

            return summary.strip()

        except (
            requests.exceptions.Timeout,
            requests.exceptions.ConnectionError
        ) as error:

            logging.warning(
                "Connection issue for %s (attempt %d): %s",
                record["id"], attempt + 1, error
            )

        except requests.exceptions.HTTPError as error:

            status_code = error.response.status_code

            if status_code not in RETRYABLE_STATUS_CODES:
                logging.error(
                    "Non-retryable HTTP error: %s",
                    error
                )
                break

            logging.warning(
                "Temporary HTTP error %d for %s",
                status_code, record["id"]
            )

        except requests.exceptions.RequestException as error:
            logging.error("API request failed: %s", error)
            break

        except (ValueError, KeyError, IndexError, TypeError):
            logging.error(
                "Invalid response received from AI server."
            )
            break

        # Exponential backoff before retrying
        if attempt < MAX_RETRIES:
            wait_time = 2 ** attempt

            logging.info(
                "Retrying in %d seconds...",
                wait_time
            )

            time.sleep(wait_time)

    return None


def main():
    """Main program execution."""

    records = load_data("sample_data.json")

    if not records:
        logging.warning("No records available to process.")
        return

    for item in records:

        cleaned = clean_record(item)

        if cleaned is None:
            continue

        logging.info(
            "Processing record: %s",
            cleaned["id"]
        )

        summary = summarize_record(cleaned)

        if summary:
            print("\nRecord ID:", cleaned["id"])
            print("Summary:", summary)

        else:
            logging.error(
                "Could not summarize record %s.",
                cleaned["id"]
            )


if __name__ == "__main__":
    main()
