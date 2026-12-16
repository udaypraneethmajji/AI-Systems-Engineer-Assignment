
from http.server import BaseHTTPRequestHandler, HTTPServer
import json


class MockAIHandler(BaseHTTPRequestHandler):

    def do_POST(self):
        content_length = int(self.headers["Content-Length"])
        request_data = self.rfile.read(content_length)
        payload = json.loads(request_data.decode("utf-8"))

        prompt = payload["messages"][0]["content"]

        if "40% of cases" in prompt:
            self.send_response(503)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        print("\nReceived request:")
        print(prompt)

        if "40% of cases" in prompt:
            summary = (
                "The drug showed effectiveness in 40% of patients "
                "but caused nausea."
            )

        elif "Null hypothesis rejected" in prompt:
            summary = (
                "The study found no significant improvement "
                "in cohort B compared with placebo."
            )

        else:
            summary = "No suitable study information was found."

        response = {
            "choices": [
                {
                    "message": {
                        "role": "assistant",
                        "content": summary
                    }
                }
            ]
        }

        response_bytes = json.dumps(response).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response_bytes)))
        self.end_headers()

        self.wfile.write(response_bytes)


server = HTTPServer(("127.0.0.1", 8000), MockAIHandler)

print("Mock AI server running at http://127.0.0.1:8000")

server.serve_forever()
