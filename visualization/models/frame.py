"""Модель кадра (снимок состояния игры)"""

from typing import Optional, Tuple, List
from .game_objects import Bomb, Bomber, Enemy, Mob


class Frame:
    """Кадр - состояние игры в конкретный момент времени"""
    
    def __init__(
        self,
        map_size: Tuple[int, int],
        walls: List[Tuple[int, int]] = None,
        obstacles: List[Tuple[int, int]] = None,
        bombs: List[Bomb] = None,
        bombers: List[Bomber] = None,
        enemies: List[Enemy] = None,
        mobs: List[Mob] = None,
        timestamp: Optional[float] = None
    ):
        self.map_size = map_size
        self.walls = walls or []
        self.obstacles = obstacles or []
        self.bombs = bombs or []
        self.bombers = bombers or []
        self.enemies = enemies or []
        self.mobs = mobs or []
        self.timestamp = timestamp
    
    @classmethod
    def from_json(cls, data: dict) -> 'Frame':
        """Создать кадр из JSON данных"""
        # Размер карты
        map_size = tuple(data.get('map_size', [50, 50]))
        
        # Арена
        arena = data.get('arena', {})
        
        # Стены и препятствия
        walls = [tuple(pos) for pos in arena.get('walls', [])]
        obstacles = [tuple(pos) for pos in arena.get('obstacles', [])]
        
        # Бомбы
        bombs = [Bomb.from_dict(bomb_data) for bomb_data in arena.get('bombs', [])]
        
        # Юниты
        bombers = [Bomber.from_dict(bomber_data) for bomber_data in data.get('bombers', [])]
        enemies = [Enemy.from_dict(enemy_data) for enemy_data in data.get('enemies', [])]
        mobs = [Mob.from_dict(mob_data) for mob_data in data.get('mobs', [])]
        
        return cls(
            map_size=map_size,
            walls=walls,
            obstacles=obstacles,
            bombs=bombs,
            bombers=bombers,
            enemies=enemies,
            mobs=mobs,
            timestamp=data.get('timestamp')
        )
    
    def validate(self) -> bool:
        """Проверка корректности данных кадра"""
        # Проверка типа и размера map_size
        if not isinstance(self.map_size, (tuple, list)) or len(self.map_size) != 2:
            return False
        
        width, height = self.map_size
        
        # Проверка типов размеров
        if not isinstance(width, int) or not isinstance(height, int):
            return False
        
        # Проверка размеров
        if width <= 0 or height <= 0:
            return False
        
        # Проверка позиций объектов
        all_positions = (
            self.walls + self.obstacles +
            [bomb.pos for bomb in self.bombs] +
            [bomber.pos for bomber in self.bombers] +
            [enemy.pos for enemy in self.enemies] +
            [mob.pos for mob in self.mobs]
        )
        
        for pos in all_positions:
            # Проверка типа позиции
            if not isinstance(pos, (tuple, list)) or len(pos) != 2:
                return False
            
            x, y = pos
            
            # Проверка типов координат
            if not isinstance(x, int) or not isinstance(y, int):
                return False
            
            # Проверка границ
            if not (0 <= x < width and 0 <= y < height):
                return False
        
        return True
    
    def get_object_at(self, x: int, y: int) -> Optional[str]:
        """Получить тип объекта в указанной позиции (для отладки)"""
        pos = (x, y)
        
        if pos in self.walls:
            return "wall"
        if pos in self.obstacles:
            return "obstacle"
        for bomb in self.bombs:
            if bomb.pos == pos:
                return "bomb"
        for bomber in self.bombers:
            if bomber.pos == pos and bomber.alive:
                return "bomber"
        for enemy in self.enemies:
            if enemy.pos == pos:
                return "enemy"
        for mob in self.mobs:
            if mob.pos == pos:
                return "mob"
        
        return None

