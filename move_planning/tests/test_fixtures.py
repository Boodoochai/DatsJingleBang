"""
Фикстуры для тестирования move_planning.
"""

from typing import Dict, Any


def create_empty_game_state(map_size: list = [20, 20]) -> Dict[str, Any]:
    """Создает пустое игровое состояние для тестирования"""
    return {
        "map_size": map_size,
        "arena": {
            "obstacles": [],
            "walls": [],
            "bombs": []
        },
        "enemies": [],
        "mobs": [],
        "bombers": []
    }


def create_game_state_with_bomb(bomb_pos: list, bomb_range: int = 2, 
                                 bomb_timer: float = 5.0,
                                 map_size: list = [20, 20]) -> Dict[str, Any]:
    """Создает игровое состояние с одной бомбой"""
    return {
        "map_size": map_size,
        "arena": {
            "obstacles": [],
            "walls": [],
            "bombs": [{"pos": bomb_pos, "range": bomb_range, "timer": bomb_timer}]
        },
        "enemies": [],
        "mobs": [],
        "bombers": []
    }


def create_game_state_with_walls(walls: list, map_size: list = [20, 20]) -> Dict[str, Any]:
    """Создает игровое состояние со стенами"""
    return {
        "map_size": map_size,
        "arena": {
            "obstacles": [],
            "walls": walls,
            "bombs": []
        },
        "enemies": [],
        "mobs": [],
        "bombers": []
    }


def create_game_state_tunnel(map_size: list = [10, 10]) -> Dict[str, Any]:
    """
    Создает игровое состояние с туннелем (закрытая область).
    Туннель: стены окружают область, есть один вход/выход.
    """
    # Создаем туннель: стены по периметру, кроме одного прохода
    walls = []
    # Верхняя и нижняя стены
    for x in range(1, 6):
        walls.append([x, 1])
        walls.append([x, 5])
    # Боковые стены
    for y in range(2, 5):
        walls.append([1, y])
        walls.append([5, y])
    
    # Оставляем проход справа
    walls.remove([5, 3])
    
    return {
        "map_size": map_size,
        "arena": {
            "obstacles": [],
            "walls": walls,
            "bombs": []
        },
        "enemies": [],
        "mobs": [],
        "bombers": []
    }


def create_bomber(pos: list, bombs_available: int = 1, 
                  can_move: bool = True, bomber_id: str = "test_bomber") -> Dict[str, Any]:
    """Создает бомбера для тестирования"""
    return {
        "id": bomber_id,
        "pos": pos,
        "bombs_available": bombs_available,
        "can_move": can_move,
        "alive": True,
        "armor": 0
    }

