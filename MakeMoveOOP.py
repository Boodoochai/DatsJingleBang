"""
ООП версия функции make_move для обратной совместимости.

Этот модуль предоставляет функцию make_move_oop, которая использует
новую ООП архитектуру, но имеет тот же интерфейс, что и оригинальная make_move.
"""

from typing import Dict, Any
from move_planning.move_planner import MovePlanner
from move_planning.game_state import GameState


def make_move_oop(game_state: Dict[str, Any]) -> Dict[str, Any]:
    """
    ООП версия функции make_move.
    
    Использует новую архитектуру с классами, но сохраняет тот же интерфейс,
    что и оригинальная функция make_move из MakeMove.py.
    
    Args:
        game_state: Словарь с данными игры в том же формате, что и для оригинальной make_move
    
    Returns:
        Словарь с move в формате {'bombers': [...]}
    """
    # Создаем объект GameState из словаря
    game_state_obj = GameState(game_state)
    
    # Создаем планировщик и генерируем move
    planner = MovePlanner(game_state_obj)
    return planner.make_move()


# Для полной обратной совместимости можно также экспортировать как make_move
# но это может вызвать конфликты, поэтому используем make_move_oop
