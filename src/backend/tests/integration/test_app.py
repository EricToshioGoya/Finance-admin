from pathlib import Path

from fastapi.testclient import TestClient
from pydantic import BaseModel
from sqlalchemy import text

from app.config import Settings
from app.main import create_app
from app.shared.domain.errors import DomainError


class _Payload(BaseModel):
    name: str


def _client(settings: Settings) -> TestClient:
    app = create_app(settings)

    @app.post("/api/v1/_test/domain-error")
    def _raise() -> None:
        raise DomainError("sample.rule_broken", status=409, field_errors={"name": "sample.taken"})

    @app.post("/api/v1/_test/validate")
    def _validate(payload: _Payload) -> _Payload:
        return payload

    return TestClient(app)


def test_domain_error_becomes_problem_details(settings: Settings) -> None:
    response = _client(settings).post("/api/v1/_test/domain-error")
    assert response.status_code == 409
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json() == {
        "type": "about:blank",
        "status": 409,
        "code": "sample.rule_broken",
        "errors": {"name": "sample.taken"},
    }


def test_validation_error_lists_fields_without_echoing_input(settings: Settings) -> None:
    response = _client(settings).post("/api/v1/_test/validate", json={"other": "secret@x.com"})
    body = response.json()
    assert response.status_code == 422
    assert body["code"] == "request.invalid"
    assert body["errors"] == {"name": "validation.missing"}
    assert "secret@x.com" not in response.text


def test_unknown_route_is_problem_404(settings: Settings) -> None:
    response = _client(settings).get("/api/v1/does-not-exist")
    assert response.status_code == 404
    assert response.json()["code"] == "http.404"


def test_security_headers_present(settings: Settings) -> None:
    response = _client(settings).get("/api/v1/openapi.json")
    assert response.status_code == 200
    assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
    assert response.headers["x-content-type-options"] == "nosniff"
    assert "strict-transport-security" not in response.headers  # only in production


def test_hsts_in_production(settings: Settings) -> None:
    prod = settings.model_copy(update={"environment": "production"})
    response = TestClient(create_app(prod)).get("/api/v1/openapi.json")
    assert response.headers["strict-transport-security"].startswith("max-age=")


def test_serves_frontend_from_same_origin(settings: Settings, tmp_path: Path) -> None:
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "app.js").write_text("console.log(1)")
    (tmp_path / "index.html").write_text("<html>spa</html>")
    client = TestClient(create_app(settings.model_copy(update={"frontend_dist": tmp_path})))
    assert client.get("/login").text == "<html>spa</html>"
    assert client.get("/assets/app.js").status_code == 200
    assert client.get("/api/v1/unknown").status_code == 404


def test_head_on_frontend_routes_answers_like_get(settings: Settings, tmp_path: Path) -> None:
    (tmp_path / "assets").mkdir()
    (tmp_path / "index.html").write_text("<html>spa</html>")
    client = TestClient(create_app(settings.model_copy(update={"frontend_dist": tmp_path})))
    for path in ("/", "/login"):
        response = client.head(path)
        assert response.status_code == 200
        assert response.content == b""
        assert response.headers["content-type"] == client.get(path).headers["content-type"]
    assert client.head("/api/v1/unknown").status_code == 404


def test_database_is_reachable(settings: Settings) -> None:
    app = create_app(settings)
    with app.state.session_factory() as session:
        assert session.execute(text("select 1")).scalar_one() == 1
