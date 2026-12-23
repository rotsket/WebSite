from src.views_transaction_and_card import leaders_transaction, total_count_cashback


def test_total_count_cashback(sample_operations_csv):
    result = list(total_count_cashback(path=sample_operations_csv))

    assert result == [
        {"last_digits": "8580", "total_spent": 5610.0, "cashback": 56.1},
        {"last_digits": "4512", "total_spent": 1000.0, "cashback": 10.0},
    ]


def test_leaders_transaction(sample_operations_csv):
    result = leaders_transaction(path=sample_operations_csv, quantity=2)

    assert len(result) == 2
    assert result[0] == {
        "Дата операции": "16.11.2026 12:05:45",
        "Сумма операции": "6000,00",
        "Категория": "Переводы",
        "Описание": "Пополнение",
    }
    assert result[1]["Сумма операции"] == "-1000,00"