"""
Класс для построения путей движения бомберов.
"""

import random
from collections import deque
from typing import List, Optional, Dict, Tuple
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
        Строит путь к цели используя BFS (breadth-first search) с обходом стен.
        
        Использует алгоритм поиска в ширину для нахождения кратчайшего пути,
        который обходит стены, препятствия и бомбы.
        
        Args:
            start_pos: Начальная позиция [x, y]
            target_pos: Целевая позиция [x, y]
        
        Returns:
            Список координат пути от старта до цели (не включая старт) или пустой список,
            если путь невозможен
        """
        start_x, start_y = start_pos[0], start_pos[1]
        target_x, target_y = target_pos[0], target_pos[1]
        
        # Если старт и цель совпадают, возвращаем пустой путь
        if start_x == target_x and start_y == target_y:
            return []
        
        # Проверяем, что стартовая и целевая позиции валидны
        if not self.validator.is_valid_cell(start_x, start_y):
            return []
        if not self.validator.is_valid_cell(target_x, target_y):
            return []
        
        # Инициализация BFS
        queue = deque([(start_x, start_y)])
        visited = {(start_x, start_y)}
        parent: Dict[Tuple[int, int], Optional[Tuple[int, int]]] = {
            (start_x, start_y): None
        }
        
        # Ортогональные направления движения
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]  # вверх, вниз, вправо, влево
        
        # BFS поиск пути
        found = False
        while queue:
            current_x, current_y = queue.popleft()
            
            # Если достигли цели, останавливаемся
            if current_x == target_x and current_y == target_y:
                found = True
                break
            
            # Проверяем все соседние клетки
            for dx, dy in directions:
                next_x = current_x + dx
                next_y = current_y + dy
                next_pos = (next_x, next_y)
                
                # Пропускаем уже посещенные клетки
                if next_pos in visited:
                    continue
                
                # Проверяем, что клетка валидна (в пределах карты, не стена, не препятствие, не бомба)
                if not self.validator.is_valid_cell(next_x, next_y):
                    continue
                
                # Добавляем клетку в очередь и отмечаем как посещенную
                visited.add(next_pos)
                parent[next_pos] = (current_x, current_y)
                queue.append(next_pos)
        
        # Если путь не найден, возвращаем пустой список
        if not found:
            return []
        
        # Восстанавливаем путь от цели к старту
        path = []
        current = (target_x, target_y)
        
        while current is not None:
            path.append([current[0], current[1]])
            current = parent[current]
        
        # Инвертируем путь, чтобы он шел от старта к цели
        path.reverse()
        
        # Удаляем стартовую позицию из пути (она не нужна, так как мы уже там находимся)
        if path and path[0] == [start_x, start_y]:
            path.pop(0)
        
        return path

