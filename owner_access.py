"""Owner password verification with the storefront's trusted server."""

import httpx2 as httpx

OWNER_ACCESS_ENDPOINT = "https://tyrikbrathwaite.pythonanywhere.com/verify-admin"


async def verify_owner_password(password: str) -> bool:
    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.post(
            OWNER_ACCESS_ENDPOINT,
            json={"password": password},
        )

    if response.status_code != 200:
        return False
    try:
        payload = response.json()
    except ValueError:
        return False
    return isinstance(payload, dict) and payload.get("authorized") is True
