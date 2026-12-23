from unittest.mock import MagicMock, patch
from src.tools import stock_is_SP500


def test_stock_is_sp500():
    mock_client = MagicMock()
    mock_client.quote.side_effect = lambda symbol: {"c": 150.25 if symbol == "AAPL" else 200.5}

    with patch("src.tools.finnhub.Client", return_value=mock_client):
        result = stock_is_SP500()

    assert len(result) == 5
    assert result[0] == {"stock": "AAPL", "price": 150.25}
    assert result[1] == {"stock": "AMZN", "price": 200.5}
