from flask import Flask, request
from verifier import verify

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 256000


@app.get("/")
def home():
    return app.send_static_file("index.html")


@app.post("/v1/verifications")
def submit():
    if (request.content_length or 0) > app.config["MAX_CONTENT_LENGTH"]:
        return {"message": "Request too large."}, 413
    body = request.get_json(silent=True)
    if (not isinstance(body, dict)
            or set(body) - {"source_text", "target_text", "domain_id", "purpose_id"}
            or body.get("domain_id", "general") not in ("general", "legal", "medical", "technical")
            or body.get("purpose_id") not in (None, "general", "publication", "internal-review", "regulatory")):
        return {"message": "Invalid submission."}, 422
    return verify(body.get("source_text"), body.get("target_text"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
