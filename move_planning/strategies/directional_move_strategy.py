"""
Стратегия направленного движения для каждого юнита.
Каждый бомбер движется в направлении, определяемом его индексом k.
"""

from random import randint
from typing import Dict, Any, List, Tuple
from .base_strategy import MoveStrategy


class DirectionalMoveStrategy(MoveStrategy):
    """
    Стратегия для направленного движения бомбера по карте.
    
    Для каждого бомбера с индексом k выбирается k-ый вектор направления
    из массива направлений на 360 градусов. Вектор умножается на множитель
    (начиная с 1) пока не найдется доступная клетка.
    """
    
    # Базовое расстояние для векторов (как в примере: клетки на расстоянии 3)
    BASE_DISTANCE = 3
    
    # Максимальный множитель - если достигли этого расстояния и клетка доступна,
    # останавливаемся и не делаем ход
    MAX_MULTIPLIER = 5
    
    def __init__(self, game_state, validator, path_builder):
        """
        Инициализирует стратегию и генерирует массив направлений.
        
        Args:
            game_state: Объект GameState с данными игры
            validator: Объект CellValidator для проверки клеток
            path_builder: Объект PathBuilder для построения путей
        """
        super().__init__(game_state, validator, path_builder)
        # Генерируем массив векторов направлений на 360 градусов
        self.direction_vectors = self._generate_direction_vectors()
    
    def _generate_direction_vectors(self) -> List[Tuple[int, int]]:
        """
        Генерирует массив из 8 целочисленных векторов направлений.
        
        Векторы равномерно распределены по кругу и имеют примерно одинаковое расстояние.
        Используются простые комбинации типа (1, 2), (-1, 2) и т.д. с разными знаками.
        
        Returns:
            Список из 8 кортежей (dx, dy) - векторов направлений
        """
        # 8 направлений, равномерно распределенных по кругу
        # Используем векторы на расстоянии примерно 3: (1, 2), (2, 1) и их варианты
        vectors = [
            (1, 2),    # Вправо-вверх
            (-1, 2),   # Влево-вверх
            (-2, 1),   # Влево-вверх (другой угол)
            (-2, -1),  # Влево-вниз
            (-1, -2),  # Влево-вниз (другой угол)
            (1, -2),   # Вправо-вниз
            (2, -1),   # Вправо-вниз (другой угол)
            (2, 1),    # Вправо-вверх (другой угол)
        ]
        
        return vectors
    
    def _get_bomber_index(self, bomber: Dict[str, Any]) -> int:
        """
        Получает индекс бомбера k в списке bombers, отсортированном по id.
        
        Сортировка по id гарантирует стабильную индексацию, чтобы каждый бомбер
        всегда получал одно и то же направление, даже если порядок бомберов
        в game_state меняется между ходами.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            Индекс бомбера в отсортированном списке bombers, или 0 если не найден
        """
        # Сортируем бомберов по id для стабильной индексации
        sorted_bombers = sorted(self.game_state.bombers, key=lambda b: b.get('id', ''))
        
        bomber_id = bomber.get('id')
        for i, b in enumerate(sorted_bombers):
            if b.get('id') == bomber_id:
                return i
        return 0
    
    def should_apply(self, bomber: Dict[str, Any]) -> bool:
        """
        Всегда возвращает True, так как это стратегия по умолчанию.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            True (стратегия по умолчанию)
        """
        return True
    
    def execute(self, bomber: Dict[str, Any]) -> Dict[str, Any]:
        """
        Выполняет стратегию направленного движения.
        
        Для бомбера с индексом k выбирает k-ый вектор направления,
        умножает его на множитель (1, 2, 3...) пока не найдет доступную клетку.
        Если путь к целевой клетке не найден (например, упёрлись в стену),
        пробует обратное направление (с минусами) от того же target.
        Если клетка доступна на расстоянии MAX_MULTIPLIER * BASE_DISTANCE,
        останавливается и не делает ход.
        
        Args:
            bomber: Словарь с данными бомбера
        
        Returns:
            Словарь с move бомбера
        """
        bomber_move = {'bombs': [], 'id': bomber['id'], 'path': []}
        
        if not bomber.get('can_move', True):
            return bomber_move
        
        # Получаем индекс бомбера k
        k = self._get_bomber_index(bomber)
        
        # Выбираем k-ый вектор направления (с циклическим повторением)
        if len(self.direction_vectors) == 0:
            return bomber_move
        
        direction_vector = self.direction_vectors[k % len(self.direction_vectors)]
        dx, dy = direction_vector
        
        # Начальная позиция бомбера
        start_pos = bomber['pos']
        start_x, start_y = start_pos[0], start_pos[1]
        
        # Пробуем умножать вектор на множители 1, 2, 3... пока не найдем доступную клетку
        for multiplier in range(1, self.MAX_MULTIPLIER + 1):
            # Вычисляем целевую позицию
            target_x = start_x + dx * multiplier
            target_y = start_y + dy * multiplier
            
            # Проверяем, что клетка валидна (в пределах карты и доступна)
            if self.validator.is_valid_cell(target_x, target_y):
                # Если достигли максимального множителя и клетка доступна,
                # останавливаемся и не делаем ход
                if multiplier >= self.MAX_MULTIPLIER:
                    return bomber_move
                
                # Нашли доступную клетку, строим к ней путь
                target_pos = [target_x, target_y]
                path = self.path_builder.build_path_to_target(start_pos, target_pos)
                if not path:
                    # Создаем новый target с обратным направлением
                    reverse_target_x = start_x + dx * multiplier
                    reverse_target_y = start_y - dy * multiplier
                    reverse_target_pos = [reverse_target_x, reverse_target_y]
                    # Пробуем построить путь к обратному target
                    path = self.path_builder.build_path_to_target(start_pos, reverse_target_pos)
                
                if not path:
                    # Создаем новый target с обратным направлением
                    reverse_target_x = start_x - dx * multiplier
                    reverse_target_y = start_y + dy * multiplier
                    reverse_target_pos = [reverse_target_x, reverse_target_y]
                    # Пробуем построить путь к обратному target
                    path = self.path_builder.build_path_to_target(start_pos, reverse_target_pos)
                # Если путь не найден (пустой), пробуем обратное направление (с минусами)
                if not path:
                    dx, dy = self.direction_vectors[randint(1, 100) % len(self.direction_vectors)]
                    # Создаем новый target с обратным направлением
                    reverse_target_x = start_x - dx * multiplier
                    reverse_target_y = start_y - dy * multiplier
                    reverse_target_pos = [reverse_target_x, reverse_target_y]
                    # Пробуем построить путь к обратному target
                    path = self.path_builder.build_path_to_target(start_pos, reverse_target_pos)
                
                bomber_move['path'] = path
                return bomber_move
        
        # Если не нашли доступную клетку в пределах MAX_MULTIPLIER,
        # возвращаем пустой ход
        return bomber_move

