"""Точка входа для визуализатора"""

import sys
import os
import json

# Импорт визуализатора (поддержка обоих вариантов запуска)
try:
    # Попытка импорта как модуль (python -m visualization.main)
    from .visualizer import Visualizer
except ImportError:
    # Если запускается напрямую (python main.py или через debugpy), используем относительный импорт
    # Добавляем родительскую директорию в путь
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    try:
        from visualizer import Visualizer
    except ImportError:
        # Последняя попытка - абсолютный импорт
        parent_dir = os.path.dirname(current_dir)
        if parent_dir not in sys.path:
            sys.path.insert(0, parent_dir)
        from visualization.visualizer import Visualizer


def load_json_from_file(filepath: str) -> dict:
    """Загрузить JSON из файла"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Файл не найден: {filepath}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Ошибка парсинга JSON: {e}")
        sys.exit(1)


# Импорт функций сохранения из отдельного модуля
try:
    from .game_saver import (
        save_json_to_file,
        save_game_sequence,
        add_frame_to_game,
        load_game_sequence,
        get_game_frame_count
    )
except ImportError:
    # Если запускается напрямую, используем относительный импорт
    try:
        from game_saver import (
            save_json_to_file,
            save_game_sequence,
            add_frame_to_game,
            load_game_sequence,
            get_game_frame_count
        )
    except ImportError:
        # Если и это не сработало, выводим предупреждение
        print("Предупреждение: модуль game_saver не найден. Функции сохранения недоступны.")


def create_example_frame() -> dict:
    """Создать пример кадра для тестирования"""
    return {
        "map_size": [30, 30],
        "arena": {
            "walls": [
                [0, 0], [0, 1], [0, 2], [0, 3], [0, 4],
                [29, 29], [29, 28], [29, 27],
                [5, 5], [5, 6], [5, 7],
                [10, 10], [11, 10], [12, 10],
                [16, 15],  # Стена справа от бомбы [15, 15] - блокирует взрыв вправо
                [15, 14]   # Стена сверху от бомбы [15, 15] - блокирует взрыв вверх
            ],
            "obstacles": [
                [5, 5], [5, 6], [10, 10], [20, 20],
                [14, 15],  # Препятствие слева от бомбы [15, 15] - взрыв пройдет через него
                [15, 16],  # Препятствие снизу от бомбы [15, 15] - взрыв пройдет через него
                [17, 12]   # Препятствие рядом с бомбой [18, 12] - для тестирования
            ],
            "bombs": [
                {"pos": [15, 15], "range": 2, "timer": 3.2},
                {"pos": [20, 20], "range": 1, "timer": 1.5},
                {"pos": [18, 12], "range": 3, "timer": 2.0},  # Новая бомба с большим радиусом
                {"pos": [8, 8], "range": 2, "timer": 1.8}     # Еще одна бомба
            ]
        },
        "bombers": [
            {"id": "b1", "pos": [10, 10], "alive": True, "bombs_available": 2, "armor": 1},
            {"id": "b2", "pos": [12, 12], "alive": True, "bombs_available": 1, "armor": 0}
        ],
        "enemies": [
            {"id": "e1", "pos": [25, 25]},
            {"id": "e2", "pos": [5, 25]}
        ],
        "mobs": [
            {"id": "m1", "pos": [15, 5], "type": "ghost"},
            {"id": "m2", "pos": [20, 10], "type": "patrol"}
        ]
    }


def main():
    """Главная функция"""
    # Создаем визуализатор
    visualizer = Visualizer(
        base_cell_size=20,
        playback_speed=2.0
    )
    
    # Если передан файл как аргумент, загружаем его
    if True:
        # Загружаем номер игры из конфигурационного файла
        config_path = os.path.join(os.path.dirname(__file__), 'game_config.json')
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                game_number = config.get('game_number', 8)
        except (FileNotFoundError, json.JSONDecodeError):
            game_number = 8  # Значение по умолчанию
        json_data = load_game_sequence(game_number)
        for i in json_data:
            visualizer.add_frame_from_json(i)
    else:
        # Иначе создаем пример кадра для демонстрации
        print("Используется пример кадра. Для загрузки из файла:")
        print("python -m visualization.main <путь_к_json_файлу>")
        print("\nДобавьте кадры через метод add_frame_from_json()")
        
        # Добавляем несколько примеров кадров для демонстрации
        example_frame = create_example_frame()
        visualizer.add_frame_from_json(example_frame)
        
        # Добавляем еще один кадр с небольшими изменениями
        example_frame2 = create_example_frame()
        example_frame2["bombers"][0]["pos"] = [11, 11]
        # Обновляем таймеры бомб
        if example_frame2["arena"]["bombs"]:
            example_frame2["arena"]["bombs"][0]["timer"] = 2.0
            if len(example_frame2["arena"]["bombs"]) > 1:
                example_frame2["arena"]["bombs"][1]["timer"] = 0.8
        visualizer.add_frame_from_json(example_frame2)
        
        # Еще один кадр
        example_frame3 = create_example_frame()
        example_frame3["bombers"][0]["pos"] = [12, 12]
        # Обновляем таймеры бомб
        if example_frame3["arena"]["bombs"]:
            example_frame3["arena"]["bombs"][0]["timer"] = 0.5
            if len(example_frame3["arena"]["bombs"]) > 1:
                example_frame3["arena"]["bombs"][1]["timer"] = 0.2
        visualizer.add_frame_from_json(example_frame3)
    
    # Запускаем визуализатор
    visualizer.run()


if __name__ == "__main__":
    main()

