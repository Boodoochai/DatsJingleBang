"""
Стратегия самоуничтожения (когда остался только один бомбер).
"""

from typing import Dict, Any
from .base_strategy import MoveStrategy


class SelfDestructionStrategy(MoveStrategy):
    """
    Стратегия самоуничтожения для случая, когда остался только один бомбер.
    
    Бомбер не двигается и ставит бомбы, чтобы самоуничтожиться.
    """
    
    def should_apply(self, bomber: Dict[str, Any]) -> bool:
        """
        Проверяет, остался ли только один бомбер.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            True если бомберов только один, False иначе
        """
        return len(self.game_state.bombers) == 1
    
    def execute(self, bomber: Dict[str, Any]) -> Dict[str, Any]:
        """
        Выполняет стратегию самоуничтожения.
        
        Бомбер не двигается (path = []), но может ставить бомбы.
        Размещение бомб будет обработано в MovePlanner через BombPlacer.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            Словарь с move бомбера (без пути, только id и пустые bombs/path)
        """
        bomber_move = {'bombs': [], 'id': bomber['id'], 'path': []}
        return bomber_move

