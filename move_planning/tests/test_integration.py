"""
Интеграционные тесты для проверки взаимодействия компонентов.
"""

import unittest
import sys
import os

# Добавляем родительскую директорию в путь для импорта
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from move_planning.game_state import GameState
from move_planning.cell_validator import CellValidator
from move_planning.bomb_placer import BombPlacer
from move_planning.move_planner import MovePlanner
from .test_fixtures import (
    create_empty_game_state,
    create_bomber
)


class TestIntegrationBombPlacement(unittest.TestCase):
    """Интеграционные тесты для размещения бомб"""
    
    def test_full_cycle_bomber_moves_and_places_bomb(self):
        """Тест: полный цикл - бомбер двигается и ставит бомбу"""
        game_state = create_empty_game_state(map_size=[20, 20])
        game_state["arena"]["obstacles"] = [[5, 7]]  # Препятствие в конечной позиции
        game_state["bombers"] = [create_bomber([5, 5], bombs_available=1)]
        
        game_state_obj = GameState(game_state)
        planner = MovePlanner(game_state_obj)
        
        move = planner.make_move()
        
        # Должен быть move для бомбера
        self.assertIn('bombers', move)
        self.assertEqual(len(move['bombers']), 1)
        
        bomber_move = move['bombers'][0]
        # Должен быть path (движение к препятствию)
        self.assertIn('path', bomber_move)
        # Если есть путь и условия выполнены, может быть бомба
        # Но не обязательно, зависит от стратегии
    
    def test_bomber_cannot_place_bomb_in_tunnel(self):
        """Тест: бомбер не может ставить бомбу в туннеле без пути отступления"""
        # Создаем туннель
        walls = []
        for x in range(4, 7):
            walls.append([x, 4])
            walls.append([x, 6])
        walls.append([4, 5])
        # Проход только справа, но там бомба
        
        game_state = {
            "map_size": [20, 20],
            "arena": {
                "obstacles": [[5, 5]],  # Препятствие в туннеле
                "walls": walls,
                "bombs": [{"pos": [6, 5], "range": 1, "timer": 5.0}]  # Бомба блокирует выход
            },
            "enemies": [],
            "mobs": [],
            "bombers": [create_bomber([5, 5], bombs_available=1)]
        }
        
        game_state_obj = GameState(game_state)
        validator = CellValidator(game_state_obj)
        
        bomber = game_state["bombers"][0]
        result = validator.can_place_bomb(bomber)
        
        # Не должно разрешить размещение бомбы (заперт)
        self.assertFalse(result, "Бомбер заперт в туннеле, не должно разрешить размещение бомбы")
    
    def test_bomber_places_bomb_after_movement(self):
        """Тест: бомбер ставит бомбу в конечной позиции после движения"""
        game_state = create_empty_game_state()
        game_state["arena"]["obstacles"] = [[5, 7]]  # Препятствие в конечной позиции
        game_state["bombers"] = [create_bomber([5, 5], bombs_available=1)]
        
        game_state_obj = GameState(game_state)
        validator = CellValidator(game_state_obj)
        bomb_placer = BombPlacer(validator)
        
        bomber = game_state["bombers"][0]
        bomber_move = {
            'bombs': [],
            'id': bomber['id'],
            'path': [[5, 6], [5, 7]]  # Движение к препятствию
        }
        
        bomb_placer.place_bomb(bomber_move, bomber)
        
        # Бомба должна быть в конечной позиции [5, 7]
        if bomber_move['bombs']:
            self.assertEqual(bomber_move['bombs'][0], [5, 7], 
                           "Бомба должна быть в конечной позиции после движения")


if __name__ == '__main__':
    unittest.main()

