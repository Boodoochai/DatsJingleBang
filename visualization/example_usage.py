"""
Пример использования визуализатора

Этот файл демонстрирует, как использовать визуализатор в вашем коде.
"""

import sys
import os

# Добавляем путь для импортов
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from visualization.visualizer import Visualizer


def example_basic_usage():
    """Базовый пример использования"""
    # Создаем визуализатор
    visualizer = Visualizer(
        base_cell_size=20,
        playback_speed=2.0
    )
    
    # Пример данных кадра
    frame_data = {
        "map_size": [30, 30],
        "arena": {
            "walls": [
                [0, 0], [0, 1], [0, 2], [0, 3], [0, 4],
                [29, 29], [29, 28], [29, 27],
                [5, 5], [5, 6], [5, 7]
            ],
            "obstacles": [
                [5, 5], [10, 10], [15, 15]
            ],
            "bombs": [
                {"pos": [15, 15], "range": 2, "timer": 3.2}
            ]
        },
        "bombers": [
            {"id": "b1", "pos": [10, 10], "alive": True, "bombs_available": 2, "armor": 1}
        ],
        "enemies": [
            {"id": "e1", "pos": [25, 25]}
        ],
        "mobs": [
            {"id": "m1", "pos": [15, 5], "type": "ghost"}
        ]
    }
    
    # Добавляем несколько кадров для демонстрации анимации
    visualizer.add_frame_from_json(frame_data)
    
    # Второй кадр - юнит переместился
    frame_data2 = frame_data.copy()
    frame_data2["bombers"][0]["pos"] = [11, 11]
    frame_data2["bombs"][0]["timer"] = 2.0
    visualizer.add_frame_from_json(frame_data2)
    
    # Третий кадр
    frame_data3 = frame_data.copy()
    frame_data3["bombers"][0]["pos"] = [12, 12]
    frame_data3["bombs"][0]["timer"] = 0.5
    visualizer.add_frame_from_json(frame_data3)
    
    # Запускаем визуализатор
    visualizer.run()


def example_from_api_response():
    """Пример использования с данными из API"""
    # Предположим, у вас есть функция, которая получает данные из API
    # api_response = get_arena_data()
    
    visualizer = Visualizer()
    
    # В цикле добавляем кадры из API
    # for response in api_responses:
    #     visualizer.add_frame_from_json(response)
    
    visualizer.run()


if __name__ == "__main__":
    example_basic_usage()

