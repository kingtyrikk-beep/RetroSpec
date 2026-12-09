"""Client for a trusted backend that creates Stripe Checkout sessions.

Set CHECKOUT_SESSION_ENDPOINT to your server endpoint. The server must validate
product IDs and quantities against its own catalog and return {"url": "https://..."}.
Never put a Stripe secret key in this Flet client.
"""

import httpx2 as httpx

CHECKOUT_SESSION_ENDPOINT = "https://tyrikbrathwaite.pythonanywhere.com/create-checkout"


async def create_checkout_session(items: list[dict[str, str | int]]) -> str:
    if not CHECKOUT_SESSION_ENDPOINT:
        raise RuntimeError("Stripe checkout isn't configured yet. Add your backend endpoint in src/checkout.py.")

    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.post(
            CHECKOUT_SESSION_ENDPOINT,
            json={"items": items},
        )
        response.raise_for_status()
        payload = response.json()

    checkout_url = payload.get("url") if isinstance(payload, dict) else None
    if not isinstance(checkout_url, str) or not checkout_url.startswith("https://"):
        raise ValueError("The checkout backend did not return a valid HTTPS checkout URL.")
    return checkout_url
