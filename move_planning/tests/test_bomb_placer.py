"""
Тесты для BombPlacer, особенно для определения конечной позиции из path.
"""

import unittest
import sys
import os

# Добавляем родительскую директорию в путь для импорта
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from move_planning.game_state import GameState
from move_planning.cell_validator import CellValidator
from move_planning.bomb_placer import BombPlacer
from .test_fixtures import (
    create_empty_game_state,
    create_game_state_with_bomb,
    create_bomber
)


class TestBombPlacer(unittest.TestCase):
    """Тесты для класса BombPlacer"""
    
    def setUp(self):
        """Настройка перед каждым тестом"""
        game_state = create_empty_game_state()
        game_state["arena"]["obstacles"] = [[5, 6]]  # Препятствие для базовых условий
        self.game_state_obj = GameState(game_state)
        self.validator = CellValidator(self.game_state_obj)
        self.bomb_placer = BombPlacer(self.validator)
    
    def test_place_bomb_no_path_uses_initial_position(self):
        """Тест: нет path, используется начальная позиция"""
        bomber = create_bomber([5, 5], bombs_available=1)
        bomber_move = {'bombs': [], 'id': bomber['id'], 'path': []}
        
        self.bomb_placer.place_bomb(bomber_move, bomber)
        
        # Бомба должна быть поставлена в начальную позицию (нет пути)
        self.assertEqual(len(bomber_move['bombs']), 1, "Должна быть поставлена одна бомба")
        self.assertEqual(bomber_move['bombs'][0], [5, 5], "Бомба должна быть в начальной позиции")
    
    def test_place_bomb_with_path_uses_final_position(self):
        """Тест: есть path, используется конечная позиция из path"""
        bomber = create_bomber([5, 5], bombs_available=1)
        bomber_move = {
            'bombs': [],
            'id': bomber['id'],
            'path': [[5, 6], [5, 7]]  # Путь, конечная позиция [5, 7]
        }
        
        # Нужно обновить game_state чтобы в конечной позиции было препятствие
        game_state = create_empty_game_state()
        game_state["arena"]["obstacles"] = [[5, 7]]  # Препятствие в конечной позиции
        self.game_state_obj = GameState(game_state)
        self.validator = CellValidator(self.game_state_obj)
        self.bomb_placer = BombPlacer(self.validator)
        
        self.bomb_placer.place_bomb(bomber_move, bomber)
        
        # Бомба должна быть поставлена в конечную позицию из path
        self.assertEqual(len(bomber_move['bombs']), 1, "Должна быть поставлена одна бомба")
        self.assertEqual(bomber_move['bombs'][0], [5, 7], "Бомба должна быть в конечной позиции path")
    
    def test_place_bomb_no_move_no_bomb(self):
        """Тест: нет движения (move_made=False), бомба не ставится"""
        bomber = create_bomber([5, 5], bombs_available=1)
        bomber_move = {'bombs': [], 'id': bomber['id'], 'path': []}
        
        # Убираем препятствие, чтобы базовые условия не выполнялись
        game_state = create_empty_game_state()
        self.game_state_obj = GameState(game_state)
        self.validator = CellValidator(self.game_state_obj)
        self.bomb_placer = BombPlacer(self.validator)
        
        self.bomb_placer.place_bomb(bomber_move, bomber)
        
        # Бомба не должна быть поставлена (нет движения)
        self.assertEqual(len(bomber_move['bombs']), 0, "Не должно быть бомб без движения")
    
    def test_place_bomb_final_position_validation(self):
        """Тест: проверка конечной позиции при размещении бомбы"""
        # Создаем ситуацию где можно ставить бомбу в начальной позиции,
        # но нельзя в конечной (нет пути отступления)
        game_state = create_empty_game_state()
        game_state["arena"]["obstacles"] = [[5, 7]]  # Препятствие в конечной позиции
        # Создаем стены вокруг конечной позиции чтобы заперть
        walls = []
        for x in range(4, 7):
            walls.append([x, 6])
            walls.append([x, 8])
        walls.append([4, 7])
        walls.append([6, 7])
        game_state["arena"]["walls"] = walls
        
        self.game_state_obj = GameState(game_state)
        self.validator = CellValidator(self.game_state_obj)
        self.bomb_placer = BombPlacer(self.validator)
        
        bomber = create_bomber([5, 5], bombs_available=1)
        bomber_move = {
            'bombs': [],
            'id': bomber['id'],
            'path': [[5, 6], [5, 7]]  # Конечная позиция [5, 7] заперта
        }
        
        self.bomb_placer.place_bomb(bomber_move, bomber)
        
        # Бомба не должна быть поставлена, так как в конечной позиции нет пути отступления
        self.assertEqual(len(bomber_move['bombs']), 0, 
                        "Не должно ставить бомбу в запертую позицию")
    
    def test_place_bomb_single_step_path(self):
        """Тест: path с одним шагом"""
        game_state = create_empty_game_state()
        game_state["arena"]["obstacles"] = [[5, 6]]
        self.game_state_obj = GameState(game_state)
        self.validator = CellValidator(self.game_state_obj)
        self.bomb_placer = BombPlacer(self.validator)
        
        bomber = create_bomber([5, 5], bombs_available=1)
        bomber_move = {
            'bombs': [],
            'id': bomber['id'],
            'path': [[5, 6]]  # Один шаг
        }
        
        self.bomb_placer.place_bomb(bomber_move, bomber)
        
        # Бомба должна быть в конечной позиции [5, 6]
        self.assertEqual(len(bomber_move['bombs']), 1)
        self.assertEqual(bomber_move['bombs'][0], [5, 6])


if __name__ == '__main__':
    unittest.main()

