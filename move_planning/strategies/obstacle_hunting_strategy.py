"""
Стратегия охоты на препятствия (движение к ближайшим препятствиям для их уничтожения).
"""

import random
from typing import Dict, Any
from .base_strategy import MoveStrategy
from move_planning.direction_manager import DirectionManager


class ObstacleHuntingStrategy(MoveStrategy):
    """
    Стратегия для движения к препятствиям с целью их уничтожения бомбами.
    
    Сортирует направления по приоритету (наличие препятствия рядом, расстояние до препятствия).
    """
    
    def __init__(self, game_state, validator, path_builder, direction_manager: DirectionManager):
        """
        Инициализирует стратегию охоты на препятствия.
        
        Args:
            game_state: Объект GameState
            validator: Объект CellValidator
            path_builder: Объект PathBuilder
            direction_manager: Объект DirectionManager
        """
        super().__init__(game_state, validator, path_builder)
        self.direction_manager = direction_manager
    
    def should_apply(self, bomber: Dict[str, Any]) -> bool:
        """
        Проверяет, есть ли препятствия на карте.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            True если есть препятствия, False иначе
        """
        return len(self.game_state.obstacles) > 0
    
    def execute(self, bomber: Dict[str, Any]) -> Dict[str, Any]:
        """
        Выполняет стратегию охоты на препятствия.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            Словарь с move бомбера
        """
        bomber_move = {'bombs': [], 'id': bomber['id'], 'path': []}
        move_made = False
        
        if not bomber.get('can_move', True):
            return bomber_move
        
        # Создаем словарь game_state для передачи в direction_manager
        game_state_dict = {
            'map_size': self.game_state.map_size,
            'arena': {
                'obstacles': self.game_state.obstacles,
                'walls': self.game_state.walls,
                'bombs': self.game_state.bombs
            }
        }
        
        # Получаем направления, отсортированные по приоритету для охоты на препятствия
        sorted_directions = self.direction_manager.get_obstacle_directions_sorted(
            bomber['pos'],
            self.game_state.obstacles,
            self.game_state.walls,
            self.game_state.get_bomb_cells(),
            game_state_dict
        )
        
        # Перемешиваем направления для разнообразия (как в оригинале)
        random.shuffle(self.direction_manager.DIRECTIONS)
        
        # Пробуем найти путь к препятствию
        for has_obstacle, neg_distance, random_val, direction, obstacle_point in sorted_directions:
            target_x = bomber['pos'][0] + direction[0]
            target_y = bomber['pos'][1] + direction[1]
            
            # Проверяем, что целевая клетка безопасна и валидна
            # Для ортогональных направлений промежуточных клеток нет,
            # поэтому просто добавляем целевую клетку напрямую
            if self.validator.is_safe_cell(target_x, target_y):
                bomber_move['path'] = [[target_x, target_y]]
                move_made = True
                
                # В оригинале здесь изменялись obstacles и walls
                # В ООП версии мы не изменяем состояние напрямую
                # Это можно сделать через game_state, если нужно
                break
        
        return bomber_move
