import json
from collections import Counter
import functools
import re
from pathlib import Path
from pprint import pprint

import pandas as pd
import logging
import os
from functools import wraps
from typing import Any, Callable, ParamSpec, TypeVar, Union, Generator, Iterator
import requests
from dotenv import load_dotenv

import src
from src.utils import json_to_dict
from src.tools import financier_operation, find_object


def length_check_card_number(correct_card_number: str) -> None:
    """ Проверяет длину номера карты."""
    len_correct_card_number = len(correct_card_number)
    valid_lengths = (13, 15, 16, 19)

    if len_correct_card_number not in valid_lengths:
        raise ValueError("Введен некорректный номер карты")


def transactions(path):
    src.tools.path = path
    transaction = financier_operation()
    return transaction


def get_mask_account(path: Union[int, str, list[dict]]) -> list[str]:
    """Берет из словаря номер карты"""
    if isinstance(path, list):
        file = path
    else:
        file = transactions(path)

    found_card_number: list[str] = []
    for item in file:
        found_card_number.append(item["Номер карты"])

    return found_card_number


def total_count_cashback(
    path: Any = "../data/operations.csv",
) -> Iterator[dict[str, Any]]:
    """Выводит общую сумму расходов и кешбэк (1% от расходов) по каждой карте."""
    file = transactions(path)

    keys_price = {"Сумма операции", "Сумма", "сумма", "Amount", "amount"}
    keys_status = {"Статус", "статус", "States", "states", "status"}
    keys_card = {"Номер карты", "номер карты", "Card", "card"}

    # Словарь для накопления расходов по картам: {"1234": 0.0}
    cards_spent: dict[str, float] = {}

    for item in file:
        status_value = ""
        found_price = 0.0
        card_number = ""

        for key, value in item.items():
            clean_key = str(key).strip()
            val_str = str(value).strip()
            if not val_str or val_str.lower() == "nan":
                continue

            if clean_key in keys_status:
                status_value = val_str.lower()
            elif clean_key in keys_price:
                found_price = float(val_str.replace(",", "."))
            elif clean_key in keys_card:
                card_number = val_str[-4:]

        # Учитываем только успешные операции, где сумма отрицательная (расход)
        if (
            (not status_value or status_value in {"ок", "ok"})
            and card_number
            and found_price < 0
        ):
            cards_spent[card_number] = cards_spent.get(card_number, 0.0) + abs(
                found_price
            )

    # Выдаем по одному словарю для каждой уникальной карты
    for digits, spent in cards_spent.items():
        total_spent = round(spent, 2)
        yield {
            "last_digits": digits,
            "total_spent": total_spent,
            "cashback": round(total_spent / 100, 2),
        }



from typing import Any


def leaders_transaction(
    path: Any = "../data/operations.csv", quantity: int = 5
) -> list[dict[str, Any]]:
    """Возвращает quantity самых крупных транзакций с датой, суммой, категорией и описанием."""
    file = transactions(path)

    valid_items = [
        item for item in file if item.get("Сумма операции") not in (None, "")
    ]
    sorted_items = sorted(
        valid_items,
        key=lambda item: float(str(item["Сумма операции"]).replace(",", ".")),
        reverse=True,
    )[:quantity]


    leaders = []
    for item in sorted_items:
        leaders.append(
            {
                "Дата операции": item.get("Дата операции"),
                "Сумма операции": item.get("Сумма операции"),
                "Категория": item.get("Категория"),
                "Описание": item.get("Описание"),
            }
        )

    return leaders


# if __name__ == "__main__":
#     result1 = get_mask_account("4111 1111 1111 1111")
#     print(result1)

if __name__ == "__main__":
    card_info = transactions("../data/operations.csv")
    print(card_info)

# def get_mask_account(path: Any = "../data/operations.csv") -> list[str]:
#     """Оставляет последние 4 цифры: **XXXX."""
#
#     file = transactions(path)
#
#     found_card_number = []
#     for item in file:
#         # for key, value in item.items():
#         #     if key in dictionary_card:
#                 # found_card_number.append(value)
#
#                 found_card_number.append({
#                     "last_digits": item["Номер карты"],
#                     "total_spent": item["Сумма операции"],
#                     "cashback": float(item["Сумма операции"].replace(",", ".")) / 100
#                 })
#     return found_card_number
