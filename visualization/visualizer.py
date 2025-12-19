"""Главный класс визуализатора"""

import pygame
import json
from typing import Optional
from frame_manager import FrameManager
from renderer import Renderer
from camera import Camera
from models.frame import Frame


class Visualizer:
    """Главный класс визуализатора"""
    
    def __init__(
        self,
        base_cell_size: int = 20,
        playback_speed: float = 2.0
    ):
        """
        Args:
            base_cell_size: Базовый размер клетки в пикселях
            playback_speed: Скорость воспроизведения в кадрах в секунду
        """
        pygame.init()
        
        self.base_cell_size = base_cell_size
        
        # Создаем камеру
        self.camera = Camera(base_cell_size=base_cell_size)
        
        # Создаем окно с минимальным размером (будет изменяться динамически)
        self.screen = pygame.display.set_mode((800, 600), pygame.RESIZABLE)
        pygame.display.set_caption("DatsJingleBang Visualizer")
        
        # Компоненты
        self.frame_manager = FrameManager(playback_speed=playback_speed)
        self.renderer = Renderer(self.screen, self.camera)
        
        # Состояние
        self.clock = pygame.time.Clock()
        self.running = False
        self.fps = 60
        self.ui_height = 120
    
    def add_frame_from_json(self, json_data: dict) -> None:
        """
        Добавить кадр из JSON данных в конец списка кадров
        
        После добавления кадра можно переключиться на него без перезапуска.
        """
        try:
            self.frame_manager.add_frame_from_json(json_data)
            # Если это первый кадр или мы на последнем кадре, переключаемся на новый
            if (self.frame_manager.current_index == -1 or 
                self.frame_manager.current_index == len(self.frame_manager.frames) - 2):
                self.frame_manager.current_index = len(self.frame_manager.frames) - 1
            # Обновляем размер окна под новый кадр
            self._resize_window_if_needed()
        except Exception as e:
            print(f"Ошибка при добавлении кадра: {e}")
    
    def add_frame_from_json_string(self, json_string: str) -> None:
        """Добавить кадр из JSON строки"""
        try:
            json_data = json.loads(json_string)
            self.add_frame_from_json(json_data)
        except json.JSONDecodeError as e:
            print(f"Ошибка парсинга JSON: {e}")
        except Exception as e:
            print(f"Ошибка при добавлении кадра: {e}")
    
    def handle_events(self) -> bool:
        """
        Обработать события
        
        Returns:
            True если нужно продолжить работу, False для выхода
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.VIDEORESIZE:
                # Обработка изменения размера окна
                self.screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                    return False
                
                # Воспроизведение/пауза
                elif event.key == pygame.K_SPACE:
                    self.frame_manager.toggle_playback()
                
                # Навигация
                elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                    self.frame_manager.stop_playback()
                    self.frame_manager.next_frame()
                    self._resize_window_if_needed()
                
                elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                    self.frame_manager.stop_playback()
                    self.frame_manager.previous_frame()
                    self._resize_window_if_needed()
                
                # Сброс к первому кадру
                elif event.key == pygame.K_r:
                    self.frame_manager.stop_playback()
                    self.frame_manager.go_to_first()
                    self._resize_window_if_needed()
                
                # Зум клавиатурой
                elif event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                    self.camera.zoom_in()
                    self._resize_window_if_needed()
                
                elif event.key == pygame.K_MINUS:
                    self.camera.zoom_out()
                    self._resize_window_if_needed()
                
                # Изменение скорости воспроизведения
                elif event.key == pygame.K_PAGEUP:
                    self.frame_manager.playback_speed = min(
                        self.frame_manager.playback_speed + 0.5, 10.0
                    )
                
                elif event.key == pygame.K_PAGEDOWN:
                    self.frame_manager.playback_speed = max(
                        self.frame_manager.playback_speed - 0.5, 0.5
                    )
            
            # Зум колесиком мыши
            if event.type == pygame.MOUSEWHEEL:
                if event.y > 0:
                    self.camera.zoom_in()
                else:
                    self.camera.zoom_out()
                self._resize_window_if_needed()
        
        return True
    
    def _resize_window_if_needed(self) -> None:
        """Изменить размер окна под видимую область текущего кадра"""
        current_frame = self.frame_manager.get_current_frame()
        if current_frame:
            visible_area = self.camera.calculate_visible_area(current_frame.bombers)
            new_width, new_height = self.camera.get_required_window_size(visible_area, self.ui_height)
            
            # Минимальные размеры окна
            min_width, min_height = 400, 300
            new_width = max(new_width, min_width)
            new_height = max(new_height, min_height)
            
            # Изменяем размер окна только если он значительно отличается
            current_width, current_height = self.screen.get_size()
            if abs(new_width - current_width) > 50 or abs(new_height - current_height) > 50:
                self.screen = pygame.display.set_mode((new_width, new_height), pygame.RESIZABLE)
    
    def update(self) -> None:
        """Обновить состояние"""
        if self.frame_manager.is_playing:
            current_time = pygame.time.get_ticks()
            if self.frame_manager.update(current_time):
                # Если переключился кадр, обновить размер окна
                self._resize_window_if_needed()
    
    def draw(self) -> None:
        """Отрисовать текущее состояние"""
        current_frame = self.frame_manager.get_current_frame()
        
        if current_frame:
            self.renderer.render_frame(current_frame)
        
        # Отрисовать UI
        self.renderer.render_ui(
            current_frame=self.frame_manager.current_index,
            total_frames=self.frame_manager.get_frame_count(),
            is_playing=self.frame_manager.is_playing,
            playback_speed=self.frame_manager.playback_speed,
            frame=current_frame
        )
        
        pygame.display.flip()
    
    def run(self) -> None:
        """Запустить главный цикл визуализатора"""
        self.running = True
        
        while self.running:
            # Обработка событий
            if not self.handle_events():
                self.running = False
                break
            
            # Обновление
            self.update()
            
            # Отрисовка
            self.draw()
            
            # Ограничение FPS
            self.clock.tick(self.fps)
        
        pygame.quit()
    
    def quit(self) -> None:
        """Завершить работу визуализатора"""
        self.running = False
