from pathlib import Path

ORDER_NUMBER = "853933"
PDF_PATH = Path(__file__).resolve().parents[1] / "app" / "data" / "invoice-demo.pdf"


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_get_order_returns_default_view_in_camel_case(client):
    response = client.get(f"/api/orders/{ORDER_NUMBER}")
    assert response.status_code == 200
    body = response.json()

    assert body["number"] == "853933"
    assert body["scenario"] == "matching"
    assert body["processing"]["title"] == "Подбираем товары"
    assert body["payment"]["code"] == "unpaid"
    assert body["totals"]["estimatedKopecks"] == 13_178_600
    assert body["totals"]["isPreliminary"] is True
    assert body["invoice"]["downloadUrl"] == f"/api/orders/{ORDER_NUMBER}/invoice"
    assert len(body["items"]) == 10
    # snake_case в ответ не попадает
    assert "estimated_kopecks" not in body["totals"]
    assert "client_name" not in body["items"][0]
    # сырые supplierName из order.json не утекают наружу — только внутри offer
    assert "supplierName" not in body["items"][0]
    assert body["items"][0]["offer"]["supplierName"].startswith("Труба ПВХ")
    assert body["items"][9]["offer"] is None
    assert response.headers["cache-control"] == "no-store"


def test_get_order_with_demo_state(client):
    response = client.get(f"/api/orders/{ORDER_NUMBER}", params={"state": "offer_ready"})
    assert response.status_code == 200
    body = response.json()

    assert body["scenario"] == "offer_ready"
    assert body["totals"]["estimatedKopecks"] == 13_674_600
    assert body["totals"]["isPreliminary"] is False
    assert all(item["offer"] is not None for item in body["items"])


def test_get_order_received_state_hides_invoice(client):
    response = client.get(f"/api/orders/{ORDER_NUMBER}", params={"state": "received"})
    assert response.status_code == 200
    body = response.json()

    assert body["invoice"]["available"] is False
    assert body["invoice"]["downloadUrl"] is None
    assert body["payment"]["code"] == "not_issued"


def test_unknown_order_returns_404(client):
    response = client.get("/api/orders/000000")
    assert response.status_code == 404
    assert response.json()["detail"] == "Заявка не найдена"

    response = client.get("/api/orders/000000/invoice")
    assert response.status_code == 404


def test_unknown_state_is_rejected(client):
    response = client.get(f"/api/orders/{ORDER_NUMBER}", params={"state": "something_else"})
    assert response.status_code == 422


def test_demo_scenarios_endpoint(client):
    response = client.get("/api/demo/scenarios")
    assert response.status_code == 200
    scenarios = response.json()

    assert [entry["code"] for entry in scenarios] == [
        "received",
        "matching",
        "clarification",
        "offer_ready",
        "shipping",
        "completed",
    ]
    assert [entry["code"] for entry in scenarios if entry["isDefault"]] == ["matching"]


def test_invoice_download_returns_pdf_attachment(client):
    response = client.get(f"/api/orders/{ORDER_NUMBER}/invoice")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    disposition = response.headers["content-disposition"]
    assert disposition.startswith("attachment")
    assert "invoice-demo.pdf" in disposition
    assert response.content.startswith(b"%PDF")
    assert len(response.content) == PDF_PATH.stat().st_size


def test_openapi_and_docs_are_served(client):
    assert client.get("/api/openapi.json").status_code == 200
    docs = client.get("/api/docs")
    assert docs.status_code == 200
    assert "swagger" in docs.text.lower()
