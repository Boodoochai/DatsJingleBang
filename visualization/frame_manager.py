"""Управление кадрами и навигация"""

from typing import Optional, List
from models.frame import Frame


class FrameManager:
    """Управление коллекцией кадров и навигацией"""
    
    def __init__(self, playback_speed: float = 2.0):
        """
        Args:
            playback_speed: Скорость воспроизведения в кадрах в секунду
        """
        self.frames: List[Frame] = []
        self.current_index: int = -1
        self.is_playing: bool = False
        self.playback_speed: float = playback_speed
        self.last_frame_time: float = 0.0
    
    def add_frame(self, frame: Frame) -> None:
        """Добавить кадр в коллекцию"""
        if frame.validate():
            self.frames.append(frame)
            # Если это первый кадр, устанавливаем его как текущий
            if self.current_index == -1:
                self.current_index = 0
        else:
            raise ValueError("Некорректные данные кадра")
    
    def add_frame_from_json(self, json_data: dict) -> None:
        """Добавить кадр из JSON данных"""
        frame = Frame.from_json(json_data)
        self.add_frame(frame)
    
    def get_current_frame(self) -> Optional[Frame]:
        """Получить текущий кадр"""
        if 0 <= self.current_index < len(self.frames):
            return self.frames[self.current_index]
        return None
    
    def next_frame(self) -> Optional[Frame]:
        """Перейти к следующему кадру"""
        if self.current_index < len(self.frames) - 1:
            self.current_index += 1
            return self.get_current_frame()
        return None
    
    def previous_frame(self) -> Optional[Frame]:
        """Перейти к предыдущему кадру"""
        if self.current_index > 0:
            self.current_index -= 1
            return self.get_current_frame()
        return None
    
    def go_to_frame(self, index: int) -> Optional[Frame]:
        """Перейти к кадру по индексу"""
        if 0 <= index < len(self.frames):
            self.current_index = index
            return self.get_current_frame()
        return None
    
    def go_to_first(self) -> Optional[Frame]:
        """Перейти к первому кадру"""
        if self.frames:
            self.current_index = 0
            return self.get_current_frame()
        return None
    
    def go_to_last(self) -> Optional[Frame]:
        """Перейти к последнему кадру"""
        if self.frames:
            self.current_index = len(self.frames) - 1
            return self.get_current_frame()
        return None
    
    def start_playback(self) -> None:
        """Начать воспроизведение"""
        self.is_playing = True
        self.last_frame_time = 0.0
    
    def stop_playback(self) -> None:
        """Остановить воспроизведение"""
        self.is_playing = False
    
    def toggle_playback(self) -> None:
        """Переключить воспроизведение"""
        if self.is_playing:
            self.stop_playback()
        else:
            self.start_playback()
    
    def update(self, current_time: float) -> bool:
        """
        Обновить состояние воспроизведения
        
        Args:
            current_time: Текущее время в миллисекундах
            
        Returns:
            True если переключился на следующий кадр
        """
        if not self.is_playing or not self.frames:
            return False
        
        # Вычисляем интервал между кадрами в миллисекундах
        frame_interval = 1000.0 / self.playback_speed
        
        if self.last_frame_time == 0.0:
            self.last_frame_time = current_time
            return False
        
        if current_time - self.last_frame_time >= frame_interval:
            self.last_frame_time = current_time
            # Переходим к следующему кадру, если он есть
            if self.current_index < len(self.frames) - 1:
                self.current_index += 1
                return True
            else:
                # Достигли конца, останавливаем воспроизведение
                self.stop_playback()
                return False
        
        return False
    
    def get_frame_count(self) -> int:
        """Получить количество кадров"""
        return len(self.frames)
    
    def clear(self) -> None:
        """Очистить все кадры"""
        self.frames.clear()
        self.current_index = -1
        self.is_playing = False
        self.last_frame_time = 0.0

