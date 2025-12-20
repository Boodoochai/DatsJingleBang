"""
Стратегия избегания центра масс бомберов (разделение бомберов).
"""

from typing import Dict, Any
from .base_strategy import MoveStrategy
from move_planning.direction_manager import DirectionManager


class CentroidAvoidanceStrategy(MoveStrategy):
    """
    Стратегия для разделения бомберов путем движения в направлении,
    противоположном взвешенному направлению к другим бомберам.
    
    Использует взвешенную сумму направлений к другим бомберам, где вес
    обратно пропорционален квадрату расстояния. Это гарантирует, что
    ближайшие бомберы имеют большее влияние, и бомберы правильно разделяются
    даже когда стоят рядом друг с другом (например, около стены).
    """
    
    def __init__(self, game_state, validator, path_builder, direction_manager: DirectionManager):
        """
        Инициализирует стратегию избегания центра масс.
        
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
        Проверяет, можно ли применить стратегию разделения.
        
        Стратегия применяется только если бомберов больше одного,
        иначе нет смысла разделяться.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            True если бомберов больше одного, False иначе
        """
        return len(self.game_state.bombers) > 1
    
    def _calculate_centroid(self) -> tuple:
        """
        Вычисляет центр масс всех бомберов.
        
        Returns:
            Кортеж (centroid_x, centroid_y) - координаты центра масс
        """
        if not self.game_state.bombers:
            return (0, 0)
        
        total_x = sum(b['pos'][0] for b in self.game_state.bombers)
        total_y = sum(b['pos'][1] for b in self.game_state.bombers)
        count = len(self.game_state.bombers)
        
        return (total_x / count, total_y / count)
    
    def _direction_to_centroid(self, bomber_pos: list, centroid: tuple) -> tuple:
        """
        Вычисляет направление от бомбера к центру масс.
        
        Args:
            bomber_pos: Позиция бомбера [x, y]
            centroid: Координаты центра масс (x, y)
        
        Returns:
            Кортеж (dx, dy) - направление к центру масс (ненормализованное)
        """
        dx = centroid[0] - bomber_pos[0]
        dy = centroid[1] - bomber_pos[1]
        return (dx, dy)
    
    def _calculate_separation_direction(self, bomber_pos: list, bomber_id: str) -> tuple:
        """
        Вычисляет взвешенное направление разделения от других бомберов.
        
        Для каждого другого бомбера вычисляется направление к нему,
        взвешенное обратно пропорционально квадрату расстояния.
        Это гарантирует, что ближайшие бомберы имеют большее влияние.
        
        Args:
            bomber_pos: Позиция текущего бомбера [x, y]
            bomber_id: ID текущего бомбера
        
        Returns:
            Кортеж (dx, dy) - взвешенное направление к другим бомберам (ненормализованное)
        """
        weighted_dx = 0.0
        weighted_dy = 0.0
        
        for other_bomber in self.game_state.bombers:
            if other_bomber['id'] == bomber_id:
                continue  # Пропускаем самого себя
            
            other_pos = other_bomber['pos']
            # Направление к другому бомберу
            dx = other_pos[0] - bomber_pos[0]
            dy = other_pos[1] - bomber_pos[1]
            
            # Вычисляем евклидово расстояние
            distance = (dx * dx + dy * dy) ** 0.5
            
            # Если бомберы стоят на одной клетке (не должно быть, но на всякий случай)
            if distance < 0.1:
                distance = 0.1
            
            # Вес обратно пропорционален квадрату расстояния
            # Ближайшие бомберы имеют гораздо больший вес
            # Это гарантирует, что когда два бомбера стоят рядом, они будут
            # в первую очередь учитывать друг друга и идти в противоположные стороны
            weight = 1.0 / (distance * distance)
            
            weighted_dx += dx * weight
            weighted_dy += dy * weight
        
        return (weighted_dx, weighted_dy)
    
    def _find_best_direction_away_from_centroid(self, bomber_pos: list, 
                                                  direction_to_centroid: tuple) -> tuple:
        """
        Находит лучшее направление движения, противоположное направлению к центру масс.
        
        Выбирает из доступных ортогональных направлений то, которое имеет
        максимальное скалярное произведение с противоположным направлением к центру.
        
        Args:
            bomber_pos: Позиция бомбера [x, y]
            direction_to_centroid: Направление к центру масс (dx, dy)
        
        Returns:
            Кортеж (direction, dot_product) - лучшее направление и его скалярное произведение,
            или (None, -float('inf')) если направлений нет
        """
        # Противоположное направление (от центра масс)
        opposite_dx = -direction_to_centroid[0]
        opposite_dy = -direction_to_centroid[1]
        
        # Нормализуем противоположное направление для вычисления скалярного произведения
        # (не обязательно до единичной длины, но нормализуем для корректного сравнения)
        magnitude = (opposite_dx ** 2 + opposite_dy ** 2) ** 0.5
        if magnitude == 0:
            # Если бомбер находится в центре масс, выбираем случайное направление
            return (self.direction_manager.DIRECTIONS[0], 0)
        
        normalized_opposite_dx = opposite_dx / magnitude
        normalized_opposite_dy = opposite_dy / magnitude
        
        best_direction = None
        best_dot_product = -float('inf')
        
        # Проверяем все доступные направления
        for direction in self.direction_manager.DIRECTIONS:
            # Вычисляем скалярное произведение между направлением и противоположным к центру
            dot_product = (direction[0] * normalized_opposite_dx + 
                          direction[1] * normalized_opposite_dy)
            
            if dot_product > best_dot_product:
                best_dot_product = dot_product
                best_direction = direction
        
        return (best_direction, best_dot_product)
    
    def execute(self, bomber: Dict[str, Any]) -> Dict[str, Any]:
        """
        Выполняет стратегию избегания центра масс.
        
        Использует взвешенное направление разделения, где ближайшие бомберы
        имеют большее влияние, что гарантирует правильное разделение даже
        когда бомберы стоят рядом друг с другом.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            Словарь с move бомбера
        """
        bomber_move = {'bombs': [], 'id': bomber['id'], 'path': []}
        
        if not bomber.get('can_move', True):
            return bomber_move
        
        # Вычисляем взвешенное направление разделения (к ближайшим другим бомберам)
        separation_direction = self._calculate_separation_direction(bomber['pos'], bomber['id'])
        
        # Вычисляем величину вектора направления
        magnitude = (separation_direction[0] ** 2 + separation_direction[1] ** 2) ** 0.5
        
        # Если нет других бомберов или они на одной позиции, используем старую логику центроида
        if magnitude < 0.001:
            centroid = self._calculate_centroid()
            direction_to_centroid = self._direction_to_centroid(bomber['pos'], centroid)
            separation_direction = (-direction_to_centroid[0], -direction_to_centroid[1])
            magnitude = (separation_direction[0] ** 2 + separation_direction[1] ** 2) ** 0.5
        
        if magnitude < 0.001:
            # Если все еще нет направления, выбираем случайное безопасное направление
            for direction in self.direction_manager.DIRECTIONS:
                target_x = bomber['pos'][0] + direction[0]
                target_y = bomber['pos'][1] + direction[1]
                if self.validator.is_safe_cell(target_x, target_y):
                    bomber_move['path'] = [[target_x, target_y]]
                    break
            return bomber_move
        
        # Нормализуем направление разделения
        normalized_dx = separation_direction[0] / magnitude
        normalized_dy = separation_direction[1] / magnitude
        
        # Находим лучшее ортогональное направление (противоположное направлению к другим бомберам)
        # Мы хотим идти ОТ других бомберов, поэтому берем противоположное направление
        opposite_dx = -normalized_dx
        opposite_dy = -normalized_dy
        
        best_direction = None
        best_dot_product = -float('inf')
        
        # Проверяем все доступные направления
        for direction in self.direction_manager.DIRECTIONS:
            # Вычисляем скалярное произведение между направлением и противоположным к другим бомберам
            dot_product = (direction[0] * opposite_dx + direction[1] * opposite_dy)
            
            if dot_product > best_dot_product:
                best_dot_product = dot_product
                best_direction = direction
        
        if best_direction is None:
            return bomber_move
        
        # Пробуем найти безопасное направление, близкое к лучшему
        # Сначала проверяем лучшее направление
        directions_to_try = [best_direction]
        
        # Добавляем остальные направления в порядке приоритета (по углу к лучшему)
        other_directions = [d for d in self.direction_manager.DIRECTIONS if d != best_direction]
        directions_to_try.extend(other_directions)
        
        # Ищем первое безопасное направление
        for direction in directions_to_try:
            target_x = bomber['pos'][0] + direction[0]
            target_y = bomber['pos'][1] + direction[1]
            
            # Проверяем, что целевая клетка безопасна и валидна
            if self.validator.is_safe_cell(target_x, target_y):
                bomber_move['path'] = [[target_x, target_y]]
                break
        
        return bomber_move

