"""
Класс для валидации клеток и проверки безопасности.
"""

from typing import Dict, Any
from ObstacleChecker import has_obstacle_nearby
from EnemyChecker import has_enemy_or_mob_nearby
from .game_state import GameState


class CellValidator:
    """
    Класс для проверки валидности и безопасности клеток на карте.
    """
    
    def __init__(self, game_state: GameState):
        """
        Инициализирует валидатор с игровым состоянием.
        
        Args:
            game_state: Объект GameState с данными игры
        """
        self.game_state = game_state
    
    def is_valid_cell(self, x: int, y: int) -> bool:
        """
        Проверяет, что клетка находится в пределах карты и не занята.
        
        Args:
            x: Координата X
            y: Координата Y
        
        Returns:
            True если клетка валидна, False иначе
        """
        return (1 <= x <= self.game_state.map_size[0] and 
                1 <= y <= self.game_state.map_size[1] and
                [x, y] not in self.game_state.obstacles and
                [x, y] not in self.game_state.walls and
                [x, y] not in self.game_state.get_bomb_cells())
    
    def is_cell_scary(self, x: int, y: int) -> bool:
        """
        Проверяет, находится ли клетка в зоне взрыва бомбы с таймером <= 2.
        
        Args:
            x: Координата X
            y: Координата Y
        
        Returns:
            True если клетка в опасной зоне, False иначе
        """
        for bomb in self.game_state.bombs:
            bomb_x, bomb_y = bomb['pos']
            if (x == bomb_x or y == bomb_y) and \
               abs(x - bomb_x) + abs(y - bomb_y) <= bomb['range'] and \
               bomb.get('timer', 0) <= 2:
                return True
        return False
    
    def is_cell_very_scary(self, x: int, y: int) -> bool:
        """
        Проверяет, находится ли клетка в зоне взрыва любой бомбы.
        
        Args:
            x: Координата X
            y: Координата Y
        
        Returns:
            True если клетка в зоне взрыва, False иначе
        """
        for bomb in self.game_state.bombs:
            bomb_x, bomb_y = bomb['pos']
            if (x == bomb_x or y == bomb_y) and \
               abs(x - bomb_x) + abs(y - bomb_y) <= bomb['range']:
                return True
        return False
    
    def is_safe_cell(self, x: int, y: int) -> bool:
        """
        Проверяет, что клетка валидна и не опасна (нет бомб, которые могут взорваться).
        
        Args:
            x: Координата X
            y: Координата Y
        
        Returns:
            True если клетка безопасна, False иначе
        """
        return (self.is_valid_cell(x, y) and 
                not self.is_cell_very_scary(x, y))
    
    def can_place_bomb(self, bomber: Dict[str, Any]) -> bool:
        """
        Проверяет условия для размещения бомбы бомбером.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            True если можно разместить бомбу, False иначе
        """
        pos = bomber['pos']
        bomb_cells = self.game_state.get_bomb_cells()
        
        return (bomber.get('bombs_available', 0) > 0 and
                pos not in bomb_cells and
                (has_obstacle_nearby(pos, self.game_state.obstacles, 
                                     self.game_state.walls, 
                                     bomb_cells) > 0 or
                 has_enemy_or_mob_nearby(pos, self.game_state.enemies, 
                                        self.game_state.mobs)))
