
# AI Systems Engineer Assignment

## Project Overview
This project processes medical research records from a JSON file, cleans and normalizes the data, and sends the study information to an OpenAI-compatible AI API for summarization.

## Technologies Used
- Python
- JSON
- Requests
- OpenAI-compatible API
- Docker
- vLLM

## Project Structure

AI-Systems-Engineer-Assignment/
│
├── main.py
├── mock_server.py
├── sample_data.json
├── requirements.txt
├── README.md
└── .gitignore

## Features
- Reads and processes JSON records.
- Handles different field names.
- Handles missing and null abstracts.
- Creates AI summarization requests.
- Handles connection errors and timeouts.
- Retries temporary server errors.
- Validates API responses.
- Logs errors without stopping the entire process.

## Installation

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Project

Start the mock server in one terminal:

```bash
python mock_server.py
```

Run the application in another terminal:

```bash
python main.py
```

## API Configuration

The application uses an OpenAI-compatible Chat Completions endpoint.

Update the API URL and model name according to the target server configuration.

## Testing

The application was tested using a local mock server for:
- Successful responses.
- Missing abstracts.
- Connection failures.
- HTTP 503 errors.
- Invalid API response structures.

## Deployment

A proposed Docker and vLLM deployment configuration for NVIDIA DGX Spark is documented separately. It requires validation on the target hardware before production use.
