"""
Модуль со стратегиями движения бомберов.
"""

from .base_strategy import MoveStrategy
from .escape_strategy import EscapeStrategy
from .self_destruction_strategy import SelfDestructionStrategy
from .obstacle_hunting_strategy import ObstacleHuntingStrategy
from .random_move_strategy import RandomMoveStrategy

__all__ = [
    'MoveStrategy',
    'EscapeStrategy',
    'SelfDestructionStrategy',
    'ObstacleHuntingStrategy',
    'RandomMoveStrategy'
]

