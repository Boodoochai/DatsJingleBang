"""
Класс для инкапсуляции данных игрового состояния.
"""

from typing import List, Dict, Any


class GameState:
    """
    Инкапсулирует данные игрового состояния для удобного доступа.
    
    Attributes:
        obstacles: Список разрушаемых препятствий
        walls: Список неразрушаемых стен
        bombs: Список бомб на карте
        enemies: Список врагов
        mobs: Список мобов
        map_size: Размер карты [width, height]
        bombers: Список бомберов
    """
    
    def __init__(self, game_state_dict: Dict[str, Any]):
        """
        Инициализирует GameState из словаря игрового состояния.
        
        Args:
            game_state_dict: Словарь с данными игры
        """
        arena = game_state_dict.get('arena', {})
        self.obstacles = arena.get('obstacles', [])
        self.walls = arena.get('walls', [])
        self.bombs = arena.get('bombs', [])
        self.enemies = game_state_dict.get('enemies', [])
        self.mobs = game_state_dict.get('mobs', [])
        self.map_size = game_state_dict.get('map_size', [0, 0])
        self.bombers = game_state_dict.get('bombers', [])
    
    def get_bomb_cells(self) -> List[List[int]]:
        """
        Возвращает список координат клеток с бомбами.
        
        Returns:
            Список координат в формате [[x1, y1], [x2, y2], ...]
        """
        return [bomb['pos'] for bomb in self.bombs]
