from flask import Flask, request, jsonify
import stripe
import os

app = Flask(__name__)

stripe.api_key = os.environ.get("STRIPE_SECRET_KEY")
PRICE_ID = os.environ.get("PRICE_ID")

# Temporary in-memory store (we’ll improve later)
LICENSES = {}

@app.route("/")
def home():
    return "iCALF Cloud Billing Running"

@app.route("/create-checkout", methods=["POST"])
def create_checkout():
    data = request.json
    uuid = data["uuid"]

    session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        mode="subscription",
        line_items=[{
            "price": PRICE_ID,
            "quantity": 1,
        }],
        metadata={"icalf_uuid": uuid},
        success_url="https://example.com/success",
        cancel_url="https://example.com/cancel"
    )

    return jsonify({"url": session.url})

@app.route("/webhook", methods=["POST"])
def webhook():
    event = request.json

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        uuid = session["metadata"]["icalf_uuid"]
        LICENSES[uuid] = True

    return "", 200

@app.route("/license/<uuid>")
def check_license(uuid):
    return jsonify({"active": LICENSES.get(uuid, False)})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5050))
    app.run(host="0.0.0.0", port=port)
