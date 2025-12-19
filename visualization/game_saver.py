"""Модуль для сохранения игр и кадров"""

import os
import json
from typing import Union, Optional
from pathlib import Path


def get_games_directory() -> Path:
    """
    Получить путь к директории для сохранения игр
    
    Returns:
        Path: Путь к директории games в visualization
    """
    # Получаем директорию, где находится этот файл
    current_dir = Path(__file__).parent
    games_dir = current_dir / "games"
    games_dir.mkdir(exist_ok=True)
    return games_dir


def get_game_filepath(game_number: Union[int, str]) -> Path:
    """
    Получить путь к файлу игры по номеру
    
    Args:
        game_number: Номер игры (int) или строка с номером
        
    Returns:
        Path: Полный путь к файлу игры
    """
    games_dir = get_games_directory()
    if isinstance(game_number, str):
        # Если передан строковый номер, проверяем, что это число
        try:
            game_number = int(game_number)
        except ValueError:
            raise ValueError(f"Номер игры должен быть числом, получено: {game_number}")
    
    filename = f"game_{game_number}.json"
    return games_dir / filename


def save_json_to_file(json_data: dict, filepath: Union[str, Path, int], indent: int = 2) -> None:
    """
    Сохранить JSON в файл
    
    Args:
        json_data: Словарь с данными для сохранения
        filepath: Путь к файлу для сохранения или номер игры (int)
        indent: Количество пробелов для отступа (по умолчанию 2)
    
    Raises:
        IOError: Если не удалось записать файл
        TypeError: Если данные не могут быть сериализованы в JSON
    """
    # Если передан номер игры (int), преобразуем в путь
    if isinstance(filepath, int):
        filepath = get_game_filepath(filepath)
    elif isinstance(filepath, str):
        # Если строка выглядит как число, тоже используем как номер игры
        try:
            filepath = get_game_filepath(int(filepath))
        except ValueError:
            # Если не число, используем как обычный путь
            filepath = Path(filepath)
    else:
        filepath = Path(filepath)
    
    try:
        # Создаем директорию, если её нет
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=indent)
    except (OSError, IOError) as e:
        raise IOError(f"Ошибка записи в файл {filepath}: {e}")
    except TypeError as e:
        raise TypeError(f"Данные не могут быть сериализованы в JSON: {e}")


def save_game_sequence(frames: list[dict], game_number: Union[int, str], indent: int = 2) -> None:
    """
    Сохранить игру как последовательность JSON кадров в файл
    
    Args:
        frames: Список словарей, каждый представляет один кадр (состояние игры)
        game_number: Номер игры (int или str)
        indent: Количество пробелов для отступа (по умолчанию 2)
    
    Raises:
        IOError: Если не удалось записать файл
        TypeError: Если данные не могут быть сериализованы в JSON
        ValueError: Если номер игры некорректен
    """
    filepath = get_game_filepath(game_number)
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(frames, f, ensure_ascii=False, indent=indent)
    except (OSError, IOError) as e:
        raise IOError(f"Ошибка записи в файл {filepath}: {e}")
    except TypeError as e:
        raise TypeError(f"Данные не могут быть сериализованы в JSON: {e}")


def load_game_sequence(game_number: Union[int, str]) -> list[dict]:
    """
    Загрузить последовательность кадров игры по номеру
    
    Args:
        game_number: Номер игры (int или str)
        
    Returns:
        list[dict]: Список кадров игры
        
    Raises:
        FileNotFoundError: Если файл игры не найден
        json.JSONDecodeError: Если файл содержит некорректный JSON
    """
    filepath = get_game_filepath(game_number)
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(f"Игра #{game_number} не найдена: {filepath}")
    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(f"Ошибка парсинга JSON в файле {filepath}: {e}")


def add_frame_to_game(frame: dict, game_number: Union[int, str], indent: int = 2) -> None:
    """
    Добавить кадр к существующей игре. Если игра не существует, создает новую.
    
    Args:
        frame: Словарь с данными кадра (состояние игры)
        game_number: Номер игры (int или str)
        indent: Количество пробелов для отступа (по умолчанию 2)
    
    Raises:
        IOError: Если не удалось записать файл
        TypeError: Если данные не могут быть сериализованы в JSON
    """
    filepath = get_game_filepath(game_number)
    
    # Пытаемся загрузить существующую игру
    frames = []
    if filepath.exists():
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                frames = json.load(f)
            # Убеждаемся, что это список
            if not isinstance(frames, list):
                frames = [frames]
        except (FileNotFoundError, json.JSONDecodeError):
            # Если файл поврежден или не может быть прочитан, начинаем заново
            frames = []
    
    # Добавляем новый кадр
    frames.append(frame)
    
    # Сохраняем обновленную последовательность
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(frames, f, ensure_ascii=False, indent=indent)
    except (OSError, IOError) as e:
        raise IOError(f"Ошибка записи в файл {filepath}: {e}")
    except TypeError as e:
        raise TypeError(f"Данные не могут быть сериализованы в JSON: {e}")


def get_game_frame_count(game_number: Union[int, str]) -> int:
    """
    Получить количество кадров в игре
    
    Args:
        game_number: Номер игры (int или str)
        
    Returns:
        int: Количество кадров в игре, 0 если игра не существует
    """
    filepath = get_game_filepath(game_number)
    
    if not filepath.exists():
        return 0
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            frames = json.load(f)
        if isinstance(frames, list):
            return len(frames)
        else:
            # Если это один кадр, возвращаем 1
            return 1
    except (FileNotFoundError, json.JSONDecodeError):
        return 0

