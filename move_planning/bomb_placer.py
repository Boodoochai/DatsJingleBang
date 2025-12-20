"""
Класс для логики размещения бомб.
"""

from typing import Dict, Any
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
    
    def should_place_bomb(self, bomber: Dict[str, Any], move_made: bool) -> bool:
        """
        Определяет, нужно ли разместить бомбу.
        
        Args:
            bomber: Словарь с данными бомбера
            move_made: Флаг, был ли сделан ход
        
        Returns:
            True если нужно разместить бомбу, False иначе
        """
        return move_made and self.validator.can_place_bomb(bomber)
    
    def place_bomb(self, bomber_move: Dict[str, Any], bomber: Dict[str, Any]) -> None:
        """
        Добавляет бомбу в move бомбера, если условия выполнены.
        
        Args:
            bomber_move: Словарь с move бомбера (будет изменен)
            bomber: Словарь с данными бомбера
        """
        move_made = len(bomber_move.get('path', [])) > 0
        if self.should_place_bomb(bomber, move_made):
            bomber_move['bombs'].append(bomber['pos'])
