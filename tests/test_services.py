from unittest.mock import MagicMock, patch

import src.services as services_module
from src.services import get_rates


def test_get_rates_success(monkeypatch):
    monkeypatch.setattr(services_module, "CACHE", {})

    mock_response = MagicMock()
    mock_response.json.return_value = {"rates": {"USD": 75.556, "EUR": 88.123}}

    with patch("src.services.requests.get", return_value=mock_response) as mock_get:
        rates = get_rates(currency=("USD", "EUR"))

        assert rates == [
            {"currency": "USD", "rate": 75.56},
            {"currency": "EUR", "rate": 88.12},
        ]
        mock_get.assert_called_once()


def test_get_rates_uses_cache(monkeypatch):
    monkeypatch.setattr(services_module, "CACHE", {"USD": 80.0, "EUR": 90.0})

    with patch("src.services.requests.get") as mock_get:
        rates = get_rates(currency=("USD", "EUR"))

        assert rates == [
            {"currency": "USD", "rate": 80.0},
            {"currency": "EUR", "rate": 90.0},
        ]
        mock_get.assert_not_called()
