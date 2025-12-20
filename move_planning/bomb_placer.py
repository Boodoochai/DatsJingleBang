"""
Класс для логики размещения бомб.
"""

from typing import Dict, Any, Optional, List
from .cell_validator import CellValidator


class BombPlacer:
    """
    Класс для определения условий и размещения бомб бомберами.
    """
    
    def __init__(self, validator: CellValidator):
        """
        Инициализирует разместитель бомб с валидатором.
        
        Args:
            validator: Объект CellValidator для проверки условий
        """
        self.validator = validator
    
    def should_place_bomb(self, bomber: Dict[str, Any], move_made: bool,
                          final_position: Optional[List[int]] = None) -> bool:
        """
        Определяет, нужно ли разместить бомбу.
        
        Args:
            bomber: Словарь с данными бомбера
            move_made: Флаг, был ли сделан ход
            final_position: Конечная позиция бомбера после движения
        
        Returns:
            True если нужно разместить бомбу, False иначе
        """
        return move_made and self.validator.can_place_bomb(bomber, final_position)
    
    def place_bomb(self, bomber_move: Dict[str, Any], bomber: Dict[str, Any]) -> None:
        """
        Добавляет бомбу в move бомбера, если условия выполнены.
        
        Определяет конечную позицию бомбера из path и использует её для проверки
        условий размещения бомбы.
        
        Args:
            bomber_move: Словарь с move бомбера (будет изменен)
            bomber: Словарь с данными бомбера
        """
        move_made = len(bomber_move.get('path', [])) > 0
        
        # Определяем конечную позицию бомбера
        # Если есть путь, конечная позиция - последняя клетка пути
        # Если пути нет, конечная позиция - начальная позиция бомбера
        if bomber_move.get('path'):
            final_position = bomber_move['path'][-1]
        else:
            final_position = bomber['pos']
        
        if self.should_place_bomb(bomber, move_made, final_position):
            # Бомба ставится в конечную позицию (после движения)
            bomber_move['bombs'].append(final_position)

