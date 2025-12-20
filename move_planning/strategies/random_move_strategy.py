"""
Стратегия случайного движения (когда нет препятствий или других приоритетов).
"""

import random
from typing import Dict, Any
from .base_strategy import MoveStrategy


class RandomMoveStrategy(MoveStrategy):
    """
    Стратегия для случайного движения бомбера по карте.
    
    Используется когда нет препятствий или других приоритетных задач.
    """
    
    # Константы для случайного движения
    RANDOM_MOVE_RANGE = 8
    
    def should_apply(self, bomber: Dict[str, Any]) -> bool:
        """
        Всегда возвращает True, так как это стратегия по умолчанию.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            True (стратегия по умолчанию)
        """
        return True
    
    def execute(self, bomber: Dict[str, Any]) -> Dict[str, Any]:
        """
        Выполняет стратегию случайного движения.
        
        Генерирует случайную цель в пределах RANDOM_MOVE_RANGE и строит к ней путь.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            Словарь с move бомбера
        """
        bomber_move = {'bombs': [], 'id': bomber['id'], 'path': []}
        
        if not bomber.get('can_move', True):
            return bomber_move
        
        # Генерируем случайную цель
        start_pos = bomber['pos']
        target_x = start_pos[0] + random.randint(-self.RANDOM_MOVE_RANGE, self.RANDOM_MOVE_RANGE)
        target_y = start_pos[1] + random.randint(-self.RANDOM_MOVE_RANGE, self.RANDOM_MOVE_RANGE)
        target_pos = [target_x, target_y]
        
        # Строим путь к цели
        path = self.path_builder.build_path_to_target(start_pos, target_pos)
        bomber_move['path'] = path
        
        return bomber_move
