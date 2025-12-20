"""
Класс для построения путей движения бомберов.
"""

import random
from typing import List, Optional
from .cell_validator import CellValidator


class PathBuilder:
    """
    Класс для построения путей с промежуточными шагами и к случайным целям.
    """
    
    # Константы для случайного движения
    RANDOM_MOVE_RANGE = 8
    
    def __init__(self, validator: CellValidator):
        """
        Инициализирует построитель пути с валидатором.
        
        Args:
            validator: Объект CellValidator для проверки клеток
        """
        self.validator = validator
    
    def build_path_with_intermediate_steps(self, start_pos: List[int], 
                                          target_pos: List[int]) -> Optional[List[List[int]]]:
        """
        Строит путь с промежуточными шагами (сначала по одной оси, потом по другой).
        
        Используется только для диагональных движений.
        Для ортогональных направлений промежуточных клеток нет - используйте прямую клетку.
        
        Пробует два варианта:
        1. Сначала двигаться по Y, потом по X
        2. Сначала двигаться по X, потом по Y
        
        Важно: проверяет безопасность промежуточных клеток, чтобы избежать прохождения
        через опасные зоны (бомбы).
        
        Args:
            start_pos: Начальная позиция [x, y]
            target_pos: Целевая позиция [x, y]
        
        Returns:
            Список координат пути или None если путь невозможен
        """
        start_x, start_y = start_pos
        target_x, target_y = target_pos
        
        # Пробуем сначала двигаться по Y, потом по X
        intermediate_x, intermediate_y = start_x, target_y
        # Проверяем безопасность промежуточной клетки (не только валидность)
        if self.validator.is_safe_cell(intermediate_x, intermediate_y):
            return [[intermediate_x, intermediate_y], [target_x, target_y]]
        
        # Пробуем сначала двигаться по X, потом по Y
        intermediate_x, intermediate_y = target_x, start_y
        # Проверяем безопасность промежуточной клетки (не только валидность)
        if self.validator.is_safe_cell(intermediate_x, intermediate_y):
            return [[intermediate_x, intermediate_y], [target_x, target_y]]
        
        return None
    
    def build_path_to_target(self, start_pos: List[int], 
                            target_pos: List[int]) -> List[List[int]]:
        """
        Строит путь к цели пошагово (для случайного движения).
        
        Двигается сначала по одной оси, затем по другой.
        
        Args:
            start_pos: Начальная позиция [x, y]
            target_pos: Целевая позиция [x, y]
        
        Returns:
            Список координат пути
        """
        path = []
        x, y = start_pos[0], start_pos[1]
        target_x, target_y = target_pos[0], target_pos[1]
        
        # Двигаемся по обеим осям одновременно (случайный выбор)
        while x != target_x and y != target_y:
            if random.randint(0, 1):
                if x < target_x:
                    x += 1
                else:
                    x -= 1
                path.append([x, y])
            else:
                if y < target_y:
                    y += 1
                else:
                    y -= 1
                path.append([x, y])
        
        # Двигаемся по оставшейся оси X
        while x != target_x:
            if x < target_x:
                x += 1
            else:
                x -= 1
            path.append([x, y])
        
        # Двигаемся по оставшейся оси Y
        while y != target_y:
            if y < target_y:
                y += 1
            else:
                y -= 1
            path.append([x, y])
        
        return path
