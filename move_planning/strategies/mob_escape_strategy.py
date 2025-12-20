"""
Стратегия побега от мобов (когда моб находится на близком расстоянии).
"""

from typing import Dict, Any, List, Tuple, Optional
from .base_strategy import MoveStrategy
from move_planning.direction_manager import DirectionManager


class MobEscapeStrategy(MoveStrategy):
    """
    Стратегия для побега от мобов, когда моб находится на манхеттенском расстоянии 2 или меньше.
    
    Бежит в противоположную сторону от моба, выбирая направление с максимальным
    скалярным произведением вектора из моба в бомбера, чтобы максимально увеличить расстояние.
    """
    
    def __init__(self, game_state, validator, path_builder, direction_manager: DirectionManager):
        """
        Инициализирует стратегию побега от мобов.
        
        Args:
            game_state: Объект GameState
            validator: Объект CellValidator
            path_builder: Объект PathBuilder
            direction_manager: Объект DirectionManager
        """
        super().__init__(game_state, validator, path_builder)
        self.direction_manager = direction_manager
        self.DETECTION_RANGE = 2  # Манхеттенское расстояние для обнаружения мобов
    
    def should_apply(self, bomber: Dict[str, Any]) -> bool:
        """
        Проверяет, находится ли поблизости моб на манхеттенском расстоянии 2 или меньше.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            True если есть моб на расстоянии <= 2, False иначе
        """
        bomber_pos = bomber['pos']
        bomber_x, bomber_y = bomber_pos[0], bomber_pos[1]
        
        # Проверяем всех мобов
        for mob in self.game_state.mobs:
            mob_pos = mob['pos']
            mob_x, mob_y = mob_pos[0], mob_pos[1]
            
            # Вычисляем манхеттенское расстояние
            manhattan_distance = abs(bomber_x - mob_x) + abs(bomber_y - mob_y)
            
            if manhattan_distance <= self.DETECTION_RANGE:
                return True
        
        return False
    
    def _find_nearest_mob(self, bomber_pos: List[int]) -> Optional[Dict[str, Any]]:
        """
        Находит ближайшего моба к бомберу на расстоянии <= DETECTION_RANGE.
        
        Args:
            bomber_pos: Позиция бомбера [x, y]
        
        Returns:
            Словарь с данными ближайшего моба или None, если мобов нет
        """
        bomber_x, bomber_y = bomber_pos[0], bomber_pos[1]
        nearest_mob = None
        min_distance = float('inf')
        
        for mob in self.game_state.mobs:
            mob_pos = mob['pos']
            mob_x, mob_y = mob_pos[0], mob_pos[1]
            
            # Вычисляем манхеттенское расстояние
            manhattan_distance = abs(bomber_x - mob_x) + abs(bomber_y - mob_y)
            
            if manhattan_distance <= self.DETECTION_RANGE and manhattan_distance < min_distance:
                min_distance = manhattan_distance
                nearest_mob = mob
        
        return nearest_mob
    
    def _sort_directions_by_distance_from_mob(self, bomber_pos: List[int], 
                                              mob_pos: List[int]) -> List[Tuple[float, Tuple[int, int]]]:
        """
        Сортирует направления по скалярному произведению с вектором из моба в бомбера.
        
        Чем больше скалярное произведение, тем дальше от моба ведет это направление.
        Вектор из моба в бомбера: (bomber_x - mob_x, bomber_y - mob_y)
        
        Args:
            bomber_pos: Позиция бомбера [x, y]
            mob_pos: Позиция моба [x, y]
        
        Returns:
            Список кортежей (скалярное_произведение, направление), отсортированный по убыванию
        """
        bomber_x, bomber_y = bomber_pos[0], bomber_pos[1]
        mob_x, mob_y = mob_pos[0], mob_pos[1]
        
        # Вектор из моба в бомбера (направление от моба к бомберу)
        direction_from_mob_dx = bomber_x - mob_x
        direction_from_mob_dy = bomber_y - mob_y
        
        # Если бомбер и моб на одной позиции, используем единичный вектор
        magnitude = (direction_from_mob_dx ** 2 + direction_from_mob_dy ** 2) ** 0.5
        if magnitude < 0.1:
            # Если они на одной позиции, выбираем случайное направление
            # Используем (1, 0) как направление по умолчанию
            direction_from_mob_dx = 1.0
            direction_from_mob_dy = 0.0
            magnitude = 1.0
        
        # Нормализуем вектор для корректного сравнения скалярных произведений
        normalized_dx = direction_from_mob_dx / magnitude
        normalized_dy = direction_from_mob_dy / magnitude
        
        # Вычисляем скалярное произведение для каждого направления
        directions_with_dot = []
        for direction in self.direction_manager.DIRECTIONS:
            # Скалярное произведение направления с вектором из моба в бомбера
            # Чем больше значение, тем дальше от моба ведет это направление
            dot_product = direction[0] * normalized_dx + direction[1] * normalized_dy
            directions_with_dot.append((dot_product, direction))
        
        # Сортируем по убыванию скалярного произведения (лучшие направления первыми)
        directions_with_dot.sort(reverse=True)
        
        return directions_with_dot
    
    def execute(self, bomber: Dict[str, Any]) -> Dict[str, Any]:
        """
        Выполняет стратегию побега от мобов.
        
        Находит ближайшего моба и выбирает направление с максимальным скалярным
        произведением с вектором из моба в бомбера, чтобы максимально увеличить расстояние.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            Словарь с move бомбера
        """
        bomber_move = {'bombs': [], 'id': bomber['id'], 'path': []}
        
        if not bomber.get('can_move', True):
            return bomber_move
        
        # Находим ближайшего моба
        nearest_mob = self._find_nearest_mob(bomber['pos'])
        
        if nearest_mob is None:
            return bomber_move
        
        # Получаем отсортированные направления (лучшие первыми)
        sorted_directions = self._sort_directions_by_distance_from_mob(
            bomber['pos'], nearest_mob['pos']
        )
        
        # Пробуем найти валидное направление (не обязательно безопасное, главное - валидное)
        # чтобы убежать от моба, даже если это означает движение в опасную зону
        for dot_product, direction in sorted_directions:
            target_x = bomber['pos'][0] + direction[0]
            target_y = bomber['pos'][1] + direction[1]
            
            # Проверяем только валидность клетки (не безопасность!)
            # Потому что убегание от моба важнее безопасности от бомб
            if self.validator.is_valid_cell(target_x, target_y):
                bomber_move['path'] = [[target_x, target_y]]
                break
        
        return bomber_move

