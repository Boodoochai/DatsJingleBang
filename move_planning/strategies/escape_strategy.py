"""
Стратегия убегания от опасности (когда бомбер находится в опасной зоне).
"""

from typing import Dict, Any
from .base_strategy import MoveStrategy
from move_planning.direction_manager import DirectionManager


class EscapeStrategy(MoveStrategy):
    """
    Стратегия для убегания от опасности, когда бомбер находится в зоне взрыва бомбы.
    
    Ищет направление, которое ведет к безопасной зоне (используя get_safe_directions_sorted).
    Может проходить через опасные клетки, если они ведут к безопасности.
    Для ортогональных направлений промежуточных клеток нет - движение происходит напрямую.
    """
    
    def __init__(self, game_state, validator, path_builder, direction_manager: DirectionManager):
        """
        Инициализирует стратегию убегания.
        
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
        Проверяет, находится ли бомбер в опасной зоне.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            True если бомбер в опасной зоне, False иначе
        """
        return self.validator.is_cell_very_scary(*bomber['pos'])
    
    def execute(self, bomber: Dict[str, Any]) -> Dict[str, Any]:
        """
        Выполняет стратегию убегания от опасности.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            Словарь с move бомбера
        """
        bomber_move = {'bombs': [], 'id': bomber['id'], 'path': []}
        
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
        
        # Получаем направления, отсортированные по безопасности
        sorted_directions = self.direction_manager.get_safe_directions_sorted(
            bomber['pos'], game_state_dict
        )
        
        # Пробуем найти путь к безопасной зоне
        # get_safe_directions_sorted уже отсортировал направления по расстоянию до безопасной зоны,
        # поэтому мы движемся в правильном направлении, даже если следующий шаг все еще в опасной зоне
        for dist, direction in sorted_directions:
            target_x = bomber['pos'][0] + direction[0]
            target_y = bomber['pos'][1] + direction[1]
            
            # Проверяем только валидность клетки (не безопасность!)
            # Потому что мы можем проходить через опасные клетки, если они ведут к безопасной зоне
            # Для ортогональных направлений промежуточных клеток нет,
            # поэтому просто добавляем целевую клетку напрямую
            if self.validator.is_valid_cell(target_x, target_y):
                bomber_move['path'] = [[target_x, target_y]]
                break
        
        return bomber_move
