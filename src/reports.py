import json
import logging
from functools import wraps
from pathlib import Path
from typing import Any, Callable, Optional

import pandas as pd

# Корень проекта (C:\Users\rots_ket\WebSite)
BASE_DIR = Path(__file__).resolve().parent.parent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def reports(filename: Optional[str] = None) -> Callable:
    """Декоратор для записи результата функции-отчёта в JSON-файл."""

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> pd.DataFrame:
            result = func(*args, **kwargs)

            if filename is None:
                # Без параметра: имя по умолчанию в папке logs
                file_to_save = BASE_DIR / "logs" / f"{func.__name__}.json"
            else:
                path_obj = Path(filename)
                # Если передано только имя файла ("report.json") -> кладём в logs/report.json
                # Если передан путь (например, tmp_path из pytest) -> используем его как есть
                file_to_save = (
                    BASE_DIR / "logs" / path_obj
                    if path_obj.parent == Path(".")
                    else path_obj
                )

            file_to_save.parent.mkdir(parents=True, exist_ok=True)

            data_to_write = (
                result.to_dict(orient="records")
                if isinstance(result, pd.DataFrame)
                else result
            )
            with open(file_to_save, "w", encoding="utf-8") as f:
                json.dump(data_to_write, f, ensure_ascii=False, indent=4, default=str)

            logger.info("Отчёт %s сохранён в %s", func.__name__, file_to_save)
            return result

        return wrapper

    return decorator


@reports(filename="spending_by_category.json")
def spending_by_category(
    transactions: pd.DataFrame,
    category: str,
    date: Optional[str] = None,
) -> pd.DataFrame:
    """Возвращает траты по заданной категории за последние три месяца от переданной даты."""
    end_date = pd.to_datetime(date, dayfirst=True) if date is not None else pd.Timestamp.now()
    start_date = end_date - pd.DateOffset(months=3)

    df = transactions.copy()
    df["Дата операции"] = pd.to_datetime(df["Дата операции"], dayfirst=True)

    filtered_df = df[
        (df["Категория"].astype(str).str.lower() == category.lower())
        & (df["Дата операции"] >= start_date)
        & (df["Дата операции"] <= end_date)
        & (df["Сумма операции"] < 0)
    ]

    return filtered_df


if __name__ == "__main__":
    data_path = BASE_DIR / "data" / "operations.xlsx"

    if data_path.exists():
        df_transactions = pd.read_excel(data_path)
    else:
        df_transactions = pd.DataFrame([
            {"Дата операции": "15.12.2021 12:00:00", "Категория": "Супермаркеты", "Сумма операции": -1500.0},
            {"Дата операции": "10.10.2021 18:30:00", "Категория": "Супермаркеты", "Сумма операции": -850.0},
            {"Дата операции": "01.08.2021 09:15:00", "Категория": "Супермаркеты", "Сумма операции": -2000.0},
            {"Дата операции": "20.11.2021 14:00:00", "Категория": "Транспорт", "Сумма операции": -300.0},
        ])

    result = spending_by_category(df_transactions, "Супермаркеты", "31.12.2021")
    print(result)
