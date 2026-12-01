import sys

import httpx

from app.config import settings


def main(email: str, senha: str) -> None:
    url = f"{settings.supabase_url}/auth/v1/token?grant_type=password"
    resposta = httpx.post(
        url,
        json={"email": email, "password": senha},
        headers={"apikey": settings.supabase_publishable_key},
        verify=False,
    )
    resposta.raise_for_status()
    print(resposta.json()["access_token"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
