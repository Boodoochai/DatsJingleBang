"""
Абстрактный базовый класс для стратегий движения бомберов.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any
from ..game_state import GameState
from ..cell_validator import CellValidator
from ..path_builder import PathBuilder


class MoveStrategy(ABC):
    """
    Абстрактный базовый класс для всех стратегий движения бомберов.
    
    Использует паттерн Strategy для инкапсуляции различных алгоритмов движения.
    """
    
    def __init__(self, game_state: GameState, validator: CellValidator, 
                 path_builder: PathBuilder):
        """
        Инициализирует стратегию с необходимыми компонентами.
        
        Args:
            game_state: Объект GameState с данными игры
            validator: Объект CellValidator для проверки клеток
            path_builder: Объект PathBuilder для построения путей
        """
        self.game_state = game_state
        self.validator = validator
        self.path_builder = path_builder
    
    @abstractmethod
    def should_apply(self, bomber: Dict[str, Any]) -> bool:
        """
        Определяет, должна ли применяться эта стратегия для данного бомбера.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            True если стратегия должна применяться, False иначе
        """
        pass
    
    @abstractmethod
    def execute(self, bomber: Dict[str, Any]) -> Dict[str, Any]:
        """
        Выполняет стратегию и возвращает move для бомбера.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            Словарь с move бомбера в формате {'bombs': [], 'id': ..., 'path': []}
        """
        pass
