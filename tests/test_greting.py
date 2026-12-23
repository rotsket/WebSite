import pytest
from src.views_greeting import greeting_home, length_check_card_number


@pytest.mark.parametrize("date, exception", [
                         ("2020-01-10 10:23:22", '"Доброе утро"'),
                         ("2020-01-10 15:50:22", '"Добрый день"'),
                         ("2020-01-10 19:43:01", '"Добрый вечер"'),
                         ("2020-01-10 03:14:22", '"Доброй ночи"'),
                         ],)
def test_greeting_home(date, exception):
    assert greeting_home(date) == exception

def test_length_check_card_number():
    assert length_check_card_number("2200 2253 7924 3618") == None
    with pytest.raises(ValueError):
        length_check_card_number("2200 2253 7924 361811111111")