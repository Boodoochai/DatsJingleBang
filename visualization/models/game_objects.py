"""Модели игровых объектов"""

from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass
class Bomb:
    """Бомба на карте"""
    pos: Tuple[int, int]  # [x, y]
    range: int
    timer: float
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Bomb':
        """Создать бомбу из словаря"""
        if 'pos' not in data:
            raise ValueError("Bomb: отсутствует обязательное поле 'pos'")
        return cls(
            pos=tuple(data['pos']),
            range=data.get('range', 1),
            timer=data.get('timer', 0.0)
        )


@dataclass
class Bomber:
    """Наш юнит (бомбер)"""
    id: str
    pos: Tuple[int, int]  # [x, y]
    alive: bool = True
    bombs_available: int = 0
    armor: int = 0
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Bomber':
        """Создать бомбера из словаря"""
        if 'id' not in data:
            raise ValueError("Bomber: отсутствует обязательное поле 'id'")
        if 'pos' not in data:
            raise ValueError("Bomber: отсутствует обязательное поле 'pos'")
        return cls(
            id=data['id'],
            pos=tuple(data['pos']),
            alive=data.get('alive', True),
            bombs_available=data.get('bombs_available', 0),
            armor=data.get('armor', 0)
        )


@dataclass
class Enemy:
    """Вражеский юнит"""
    id: str
    pos: Tuple[int, int]  # [x, y]
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Enemy':
        """Создать врага из словаря"""
        if 'id' not in data:
            raise ValueError("Enemy: отсутствует обязательное поле 'id'")
        if 'pos' not in data:
            raise ValueError("Enemy: отсутствует обязательное поле 'pos'")
        return cls(
            id=data['id'],
            pos=tuple(data['pos'])
        )


@dataclass
class Mob:
    """Моб (призрак или патрульный)"""
    id: str
    pos: Tuple[int, int]  # [x, y]
    type: str = "ghost"  # "ghost" или "patrol"
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Mob':
        """Создать моба из словаря"""
        if 'id' not in data:
            raise ValueError("Mob: отсутствует обязательное поле 'id'")
        if 'pos' not in data:
            raise ValueError("Mob: отсутствует обязательное поле 'pos'")
        return cls(
            id=data['id'],
            pos=tuple(data['pos']),
            type=data.get('type', 'ghost')
        )

