"""
Класс для валидации клеток и проверки безопасности.
"""

from collections import deque
from typing import Dict, Any, List, Optional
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
    
    def has_safe_escape_route(self, x: int, y: int) -> bool:
        """
        Проверяет, есть ли безопасный путь отступления из данной клетки.
        
        Используется для предотвращения установки бомбы в туннеле,
        где бомбер может запереть себя. Проверяет соседние ортогональные клетки.
        
        Args:
            x: Координата X
            y: Координата Y
        
        Returns:
            True если есть хотя бы одна соседняя безопасная клетка, False иначе
        """
        # Проверяем все ортогональные направления
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        
        for dx, dy in directions:
            next_x = x + dx
            next_y = y + dy
            
            # Проверяем, что соседняя клетка безопасна
            if self.is_safe_cell(next_x, next_y):
                # Нашли хотя бы одно безопасное направление для отступления
                return True
        
        # Не нашли безопасного пути отступления
        return False
    
    def can_reach_safe_zone_from_position(self, x: int, y: int, 
                                          additional_walls: Optional[List[List[int]]] = None) -> bool:
        """
        Проверяет, есть ли путь до безопасной зоны из заданной позиции.
        
        Использует BFS для поиска безопасной клетки (не в зоне взрыва существующих бомб).
        Учитывает дополнительные препятствия как стены (например, бомба которая будет поставлена).
        Ограничивает поиск до 8 шагов (бомба взрывается через 8 секунд, нужно успеть уйти быстро).
        
        Args:
            x: Координата X стартовой позиции
            y: Координата Y стартовой позиции
            additional_walls: Дополнительные клетки, которые считаются стенами (например, бомба)
        
        Returns:
            True если есть путь до безопасной зоны в пределах 8 шагов, False иначе
        """
        # Инициализируем дополнительные стены
        if additional_walls is None:
            additional_walls = []
        
        # Преобразуем дополнительные стены в множество для быстрой проверки
        additional_walls_set = set()
        for wall in additional_walls:
            if isinstance(wall, (list, tuple)) and len(wall) >= 2:
                additional_walls_set.add((wall[0], wall[1]))
        
        # Проверяем границы карты
        if not (1 <= x <= self.game_state.map_size[0] and 
                1 <= y <= self.game_state.map_size[1]):
            return False
        
        # Если стартовая позиция сама является стеной или дополнительным препятствием
        if ([x, y] in self.game_state.walls or
            [x, y] in self.game_state.obstacles or
            [x, y] in self.game_state.get_bomb_cells() or
            (x, y) in additional_walls_set):
            return False
        
        # Если стартовая позиция уже безопасна - возвращаем True
        if not self.is_cell_very_scary(x, y):
            return True
        
        # Инициализация BFS
        queue = deque([(x, y, 0)])  # (x, y, distance)
        visited = {(x, y)}
        max_distance = 8  # Ограничиваем поиск 8 шагами
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]  # вверх, вниз, влево, вправо
        
        # BFS поиск
        while queue:
            current_x, current_y, distance = queue.popleft()
            
            # Если превысили максимальное расстояние - прекращаем поиск
            if distance >= max_distance:
                continue
            
            # Проверяем все соседние клетки
            for dx, dy in directions:
                next_x = current_x + dx
                next_y = current_y + dy
                
                # Пропускаем уже посещенные клетки
                if (next_x, next_y) in visited:
                    continue
                
                # Проверяем границы карты
                if not (1 <= next_x <= self.game_state.map_size[0] and 
                        1 <= next_y <= self.game_state.map_size[1]):
                    continue
                
                # Проверяем, что клетка не является препятствием, стеной или бомбой
                if ([next_x, next_y] in self.game_state.obstacles or
                    [next_x, next_y] in self.game_state.walls or
                    [next_x, next_y] in self.game_state.get_bomb_cells() or
                    (next_x, next_y) in additional_walls_set):
                    continue
                
                # Если нашли безопасную клетку (не в зоне взрыва) - возвращаем True
                if not self.is_cell_very_scary(next_x, next_y):
                    return True
                
                # Добавляем клетку в очередь для дальнейшего поиска
                visited.add((next_x, next_y))
                queue.append((next_x, next_y, distance + 1))
        
        # Не нашли безопасную зону в пределах 8 шагов
        return False
    
    def can_place_bomb(self, bomber: Dict[str, Any], 
                       final_position: Optional[List[int]] = None) -> bool:
        """
        Проверяет условия для размещения бомбы бомбером.
        
        Также проверяет наличие безопасного пути отступления,
        чтобы избежать запирания бомбера в туннеле.
        
        Args:
            bomber: Словарь с данными бомбера
            final_position: Конечная позиция бомбера после движения. 
                          Если не указана, используется bomber['pos']
        
        Returns:
            True если можно разместить бомбу, False иначе
        """
        # Определяем позицию для проверки (конечная позиция после движения)
        if final_position is None:
            final_position = bomber['pos']
        
        bomb_cells = self.game_state.get_bomb_cells()
        
        # Базовые условия размещения бомбы
        basic_conditions = (
            bomber.get('bombs_available', 0) > 0 and
            final_position not in bomb_cells and
            (has_obstacle_nearby(final_position, self.game_state.obstacles, 
                                 self.game_state.walls, 
                                 bomb_cells) > 0 or
             has_enemy_or_mob_nearby(final_position, self.game_state.enemies, 
                                    self.game_state.mobs))
        )
        
        if not basic_conditions:
            return False
        
        # Дополнительная проверка: есть ли безопасный путь отступления
        # Это предотвращает запирание бомбера в туннеле
        # Проверяем соседние клетки из конечной позиции, представляя что там будет бомба
        
        # Проверяем все соседние направления из конечной позиции
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        for dx, dy in directions:
            next_x = final_position[0] + dx
            next_y = final_position[1] + dy
            
            # Проверяем, что клетка валидна (в пределах карты, не препятствие, не стена, не бомба)
            if not (1 <= next_x <= self.game_state.map_size[0] and 
                    1 <= next_y <= self.game_state.map_size[1]):
                continue
            
            if ([next_x, next_y] in self.game_state.obstacles or
                [next_x, next_y] in self.game_state.walls or
                [next_x, next_y] in bomb_cells):
                continue
            
            # Проверяем, есть ли путь до безопасной зоны из этой соседней клетки
            # Учитываем, что в конечной позиции будет бомба (дополнительное препятствие)
            if self.can_reach_safe_zone_from_position(next_x, next_y, 
                                                      additional_walls=[final_position]):
                # Нашли соседнюю клетку с путем до безопасной зоны
                return True
        
        # Если ни одна соседняя клетка не имеет пути до безопасной зоны, бомбу ставить нельзя
        return False

