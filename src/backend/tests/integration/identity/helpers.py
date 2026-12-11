from typing import Any

from fastapi.testclient import TestClient

PASSWORD = "a long passphrase"


def sign_up(
    client: TestClient,
    email: str = "ana@example.com",
    password: str = PASSWORD,
    currency: str = "BRL",
    language: str = "pt-BR",
) -> Any:
    return client.post(
        "/api/v1/auth/sign-up",
        json={"email": email, "password": password, "baseCurrency": currency, "language": language},
    )


def login(client: TestClient, email: str = "ana@example.com", password: str = PASSWORD) -> Any:
    return client.post("/api/v1/auth/login", json={"email": email, "password": password})
