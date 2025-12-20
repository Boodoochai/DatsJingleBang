"""
Главный класс для планирования ходов всех бомберов.
"""

from typing import Dict, Any
from .game_state import GameState
from .cell_validator import CellValidator
from .path_builder import PathBuilder
from .bomb_placer import BombPlacer
from .direction_manager import DirectionManager
from .strategies.escape_strategy import EscapeStrategy
from .strategies.self_destruction_strategy import SelfDestructionStrategy
from .strategies.obstacle_hunting_strategy import ObstacleHuntingStrategy
from .strategies.random_move_strategy import RandomMoveStrategy


class MovePlanner:
    """
    Главный класс, координирующий все компоненты для планирования ходов бомберов.
    
    Использует паттерн Strategy для выбора подходящей стратегии движения
    для каждого бомбера в порядке приоритета.
    """
    
    def __init__(self, game_state: GameState):
        """
        Инициализирует планировщик ходов с игровым состоянием.
        
        Args:
            game_state: Объект GameState с данными игры
        """
        self.game_state = game_state
        self.validator = CellValidator(game_state)
        self.path_builder = PathBuilder(self.validator)
        self.bomb_placer = BombPlacer(self.validator)
        self.direction_manager = DirectionManager(game_state)
        
        # Инициализация стратегий в порядке приоритета
        # Первая подходящая стратегия будет использована
        self.strategies = [
            SelfDestructionStrategy(game_state, self.validator, self.path_builder),
            EscapeStrategy(game_state, self.validator, self.path_builder, self.direction_manager),
            ObstacleHuntingStrategy(game_state, self.validator, self.path_builder, self.direction_manager),
            RandomMoveStrategy(game_state, self.validator, self.path_builder)
        ]
    
    def make_move(self) -> Dict[str, Any]:
        """
        Главный метод, генерирующий move для всех бомберов.
        
        Returns:
            Словарь с move в формате {'bombers': [...]}
        """
        move = {'bombers': []}
        
        for bomber in self.game_state.bombers:
            bomber_move = self._plan_bomber_move(bomber)
            if bomber_move:
                move['bombers'].append(bomber_move)
        
        return move
    
    def _plan_bomber_move(self, bomber: Dict[str, Any]) -> Dict[str, Any]:
        """
        Планирует ход для одного бомбера.
        
        Выбирает подходящую стратегию и применяет её, затем размещает бомбу если нужно.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            Словарь с move бомбера или None если ход невозможен
        """
        if not bomber.get('can_move', True):
            # Если бомбер не может двигаться, всё равно создаём move для размещения бомбы
            bomber_move = {'bombs': [], 'id': bomber['id'], 'path': []}
            self.bomb_placer.place_bomb(bomber_move, bomber)
            return bomber_move if bomber_move['bombs'] or bomber_move['path'] else None
        
        # Выбираем подходящую стратегию
        for strategy in self.strategies:
            if strategy.should_apply(bomber):
                bomber_move = strategy.execute(bomber)
                # Для стратегии самоуничтожения ставим бомбы даже без движения
                if isinstance(strategy, SelfDestructionStrategy):
                    # Принудительно размещаем бомбу, если возможно
                    if self.validator.can_place_bomb(bomber):
                        bomber_move['bombs'].append(bomber['pos'])
                else:
                    # Для остальных стратегий используем стандартную логику
                    self.bomb_placer.place_bomb(bomber_move, bomber)
                return bomber_move
        
        return None

