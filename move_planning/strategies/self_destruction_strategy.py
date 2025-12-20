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
        Проверяет, остался ли только один живой бомбер.
        
        Учитывает флаг 'alive' для каждого бомбера. Стратегия применяется,
        если остался только один живой бомбер (включая текущего).
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            True если остался только один живой бомбер, False иначе
        """
        # Подсчитываем только живых бомберов
        alive_bombers = [b for b in self.game_state.bombers if b.get('alive', True)]
        return len(alive_bombers) == 1 and bomber.get('alive', True)
    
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

