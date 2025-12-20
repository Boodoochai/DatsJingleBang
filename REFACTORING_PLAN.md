# План рефакторинга MakeMove.py в ООП стиле

## Анализ текущей функции `make_move`

### Проблемы текущей реализации:

1. **Огромная функция** (147 строк) с множественной ответственностью
2. **Глубокая вложенность** условий (до 4-5 уровней)
3. **Дублирование кода**:
   - Проверки валидности клеток повторяются 3+ раза
   - Построение пути с промежуточными шагами дублируется
   - Логика размещения бомб повторяется
4. **Смешение ответственностей**:
   - Извлечение данных из game_state
   - Валидация клеток
   - Выбор стратегии движения
   - Построение пути
   - Размещение бомб
5. **Изменение состояния** obstacles и walls внутри функции (побочные эффекты)
6. **Магические числа**: 100000, 2, -8, 8, 0, 1
7. **Сложные условия** с множественными проверками

### Структура текущей функции:

```
make_move(game_state):
  1. Извлечение данных (obstacles, walls, bombs, enemies, mobs)
  2. Инициализация move структуры
  3. Для каждого бомбера:
     a. Escape Strategy (если is_cell_very_scary)
        - Поиск безопасного направления
        - Построение пути с промежуточными шагами
     b. Obstacle Hunting Strategy (если есть obstacles)
        - Сортировка направлений по расстоянию до препятствий
        - Построение пути к препятствию
        - Размещение бомбы (если условия выполнены)
     c. Random Move Strategy (иначе)
        - Генерация случайной цели
        - Построение пути к цели
        - Размещение бомбы (если условия выполнены)
```

---

## План рефакторинга

### 1. Создать класс `GameState` (или `ArenaState`)
**Ответственность**: Инкапсуляция данных игрового состояния

```python
class GameState:
    def __init__(self, game_state_dict):
        self.obstacles = game_state_dict['arena']['obstacles']
        self.walls = game_state_dict['arena']['walls']
        self.bombs = game_state_dict['arena']['bombs']
        self.enemies = game_state_dict.get('enemies', [])
        self.mobs = game_state_dict.get('mobs', [])
        self.map_size = game_state_dict['map_size']
        self.bombers = game_state_dict['bombers']
    
    def get_bomb_cells(self):
        return [bomb['pos'] for bomb in self.bombs]
```

**Преимущества**: 
- Единая точка доступа к данным
- Легко тестировать
- Можно добавить валидацию

---

### 2. Создать класс `CellValidator`
**Ответственность**: Валидация клеток и проверка безопасности

```python
class CellValidator:
    def __init__(self, game_state: GameState):
        self.game_state = game_state
    
    def is_valid_cell(self, x, y):
        """Проверяет, что клетка в пределах карты и не занята"""
        return (1 <= x <= self.game_state.map_size[0] and 
                1 <= y <= self.game_state.map_size[1] and
                [x, y] not in self.game_state.obstacles and
                [x, y] not in self.game_state.walls and
                [x, y] not in self.game_state.get_bomb_cells())
    
    def is_safe_cell(self, x, y):
        """Проверяет, что клетка не опасна (нет бомб)"""
        return self.is_valid_cell(x, y) and not is_cell_very_scary(x, y, self.game_state.bombs)
    
    def can_place_bomb(self, bomber):
        """Проверяет условия для размещения бомбы"""
        pos = bomber['pos']
        return (bomber['bombs_available'] > 0 and
                pos not in self.game_state.get_bomb_cells() and
                (has_obstacle_nearby(pos, self.game_state.obstacles, 
                                     self.game_state.walls, 
                                     self.game_state.get_bomb_cells()) > 0 or
                 has_enemy_or_mob_nearby(pos, self.game_state.enemies, 
                                        self.game_state.mobs)))
```

**Преимущества**:
- Убирает дублирование проверок
- Централизует логику валидации
- Легко расширять новыми проверками

---

### 3. Создать класс `PathBuilder`
**Ответственность**: Построение пути с промежуточными шагами

```python
class PathBuilder:
    def __init__(self, validator: CellValidator):
        self.validator = validator
    
    def build_path_with_intermediate_steps(self, start_pos, target_pos):
        """
        Строит путь с промежуточными шагами (сначала по одной оси, потом по другой)
        Возвращает список координат пути или None если путь невозможен
        """
        start_x, start_y = start_pos
        target_x, target_y = target_pos
        
        path = []
        
        # Пробуем сначала двигаться по Y, потом по X
        intermediate_x, intermediate_y = start_x, target_y
        if self.validator.is_valid_cell(intermediate_x, intermediate_y):
            path.append([intermediate_x, intermediate_y])
            path.append([target_x, target_y])
            return path
        
        # Пробуем сначала двигаться по X, потом по Y
        intermediate_x, intermediate_y = target_x, start_y
        if self.validator.is_valid_cell(intermediate_x, intermediate_y):
            path.append([intermediate_x, intermediate_y])
            path.append([target_x, target_y])
            return path
        
        return None
    
    def build_path_to_target(self, start_pos, target_pos):
        """Строит путь к цели пошагово"""
        # Реализация построения пути к случайной цели
        pass
```

**Преимущества**:
- Убирает дублирование логики построения пути
- Легко тестировать отдельно
- Можно добавить разные алгоритмы построения пути

---

### 4. Создать абстрактный класс `MoveStrategy` и конкретные стратегии

**Базовый класс**:
```python
from abc import ABC, abstractmethod

class MoveStrategy(ABC):
    def __init__(self, game_state: GameState, validator: CellValidator, path_builder: PathBuilder):
        self.game_state = game_state
        self.validator = validator
        self.path_builder = path_builder
    
    @abstractmethod
    def should_apply(self, bomber) -> bool:
        """Определяет, должна ли применяться эта стратегия"""
        pass
    
    @abstractmethod
    def execute(self, bomber) -> dict:
        """Выполняет стратегию и возвращает move для бомбера"""
        pass
```

**Конкретные стратегии**:

#### 4.1. `EscapeStrategy` (убегание от опасности)
```python
class EscapeStrategy(MoveStrategy):
    def should_apply(self, bomber) -> bool:
        return is_cell_very_scary(*bomber['pos'], self.game_state.bombs)
    
    def execute(self, bomber) -> dict:
        # Логика убегания (строки 32-62 из оригинального кода)
        pass
```

#### 4.2. `ObstacleHuntingStrategy` (охота на препятствия)
```python
class ObstacleHuntingStrategy(MoveStrategy):
    def should_apply(self, bomber) -> bool:
        return len(self.game_state.obstacles) > 0
    
    def execute(self, bomber) -> dict:
        # Логика движения к препятствиям (строки 63-108)
        pass
```

#### 4.3. `RandomMoveStrategy` (случайное движение)
```python
class RandomMoveStrategy(MoveStrategy):
    def should_apply(self, bomber) -> bool:
        return True  # Стратегия по умолчанию
    
    def execute(self, bomber) -> dict:
        # Логика случайного движения (строки 109-144)
        pass
```

**Преимущества**:
- Паттерн Strategy - легко добавлять новые стратегии
- Каждая стратегия изолирована и тестируема
- Убирает огромные if-elif-else блоки

---

### 5. Создать класс `BombPlacer`
**Ответственность**: Логика размещения бомб

```python
class BombPlacer:
    def __init__(self, validator: CellValidator):
        self.validator = validator
    
    def should_place_bomb(self, bomber, move_made: bool) -> bool:
        """Определяет, нужно ли разместить бомбу"""
        return (move_made and 
                self.validator.can_place_bomb(bomber))
    
    def place_bomb(self, bomber_move: dict, bomber) -> None:
        """Добавляет бомбу в move"""
        if self.should_place_bomb(bomber, len(bomber_move.get('path', [])) > 0):
            bomber_move['bombs'].append(bomber['pos'])
```

**Преимущества**:
- Выделяет логику размещения бомб
- Убирает дублирование
- Легко изменить условия размещения

---

### 6. Создать класс `DirectionManager`
**Ответственность**: Управление направлениями движения и их приоритетами

```python
class DirectionManager:
    DIRECTIONS = [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    
    def __init__(self, game_state: GameState):
        self.game_state = game_state
    
    def get_safe_directions_sorted(self, pos):
        """Возвращает направления, отсортированные по безопасности"""
        # Логика из EscapeStrategy
        pass
    
    def get_obstacle_directions_sorted(self, pos):
        """Возвращает направления, отсортированные по расстоянию до препятствий"""
        # Логика из ObstacleHuntingStrategy
        pass
```

---

### 7. Главный класс `MovePlanner`
**Ответственность**: Координация всех компонентов и генерация move

```python
class MovePlanner:
    def __init__(self, game_state: GameState):
        self.game_state = game_state
        self.validator = CellValidator(game_state)
        self.path_builder = PathBuilder(self.validator)
        self.bomb_placer = BombPlacer(self.validator)
        self.direction_manager = DirectionManager(game_state)
        
        # Инициализация стратегий в порядке приоритета
        self.strategies = [
            EscapeStrategy(game_state, self.validator, self.path_builder),
            ObstacleHuntingStrategy(game_state, self.validator, self.path_builder, self.direction_manager),
            RandomMoveStrategy(game_state, self.validator, self.path_builder)
        ]
    
    def make_move(self) -> dict:
        """Главный метод, генерирующий move для всех бомберов"""
        move = {'bombers': []}
        
        for bomber in self.game_state.bombers:
            bomber_move = self._plan_bomber_move(bomber)
            if bomber_move:
                move['bombers'].append(bomber_move)
        
        return move
    
    def _plan_bomber_move(self, bomber) -> dict:
        """Планирует ход для одного бомбера"""
        if not bomber.get('can_move', True):
            return None
        
        # Выбираем подходящую стратегию
        for strategy in self.strategies:
            if strategy.should_apply(bomber):
                bomber_move = strategy.execute(bomber)
                # Размещаем бомбу если нужно
                self.bomb_placer.place_bomb(bomber_move, bomber)
                return bomber_move
        
        return None
```

---

## Структура файлов после рефакторинга

```
move_planning/
├── __init__.py
├── game_state.py          # GameState класс
├── cell_validator.py      # CellValidator класс
├── path_builder.py        # PathBuilder класс
├── bomb_placer.py         # BombPlacer класс
├── direction_manager.py   # DirectionManager класс
├── strategies/
│   ├── __init__.py
│   ├── base_strategy.py   # MoveStrategy абстрактный класс
│   ├── escape_strategy.py
│   ├── obstacle_hunting_strategy.py
│   └── random_move_strategy.py
└── move_planner.py        # MovePlanner главный класс
```

**Или можно оставить всё в одном файле, но разделить на классы**

---

## Преимущества рефакторинга

1. **Читаемость**: Каждый класс имеет одну ответственность
2. **Тестируемость**: Каждый компонент можно тестировать отдельно
3. **Расширяемость**: Легко добавить новые стратегии движения
4. **Поддерживаемость**: Изменения в одной части не влияют на другие
5. **Переиспользование**: Компоненты можно использовать в других местах
6. **Устранение дублирования**: Общая логика вынесена в отдельные классы

---

## Порядок реализации

1. ✅ Создать `GameState` класс
2. ✅ Создать `CellValidator` класс
3. ✅ Создать `PathBuilder` класс
4. ✅ Создать `BombPlacer` класс
5. ✅ Создать базовый `MoveStrategy` и конкретные стратегии
6. ✅ Создать `DirectionManager` класс
7. ✅ Создать `MovePlanner` класс
8. ✅ Обновить `MakeMove.py` для использования нового API
9. ✅ Протестировать функциональность
10. ✅ Удалить старый код

---

## Примечания

- Сохранить обратную совместимость с существующим API (функция `make_move` должна работать)
- Можно использовать type hints для лучшей читаемости
- Добавить docstrings для всех классов и методов
- Рассмотреть использование констант вместо магических чисел
