"""Отрисовка кадра на экране pygame"""

import pygame
from typing import Optional, List, Tuple
from models.frame import Frame
from camera import Camera
from utils.colors import (
    BACKGROUND_COLOR,
    GRID_COLOR,
    WALL,
    OBSTACLE,
    BOMB_COLOR,
    BOMB_TEXT_COLOR,
    BOMB_EXPLOSION_RANGE,
    BOMBER_COLORS,
    ENEMY_COLOR,
    MOB_COLOR,
    TEXT_COLOR,
    UI_BACKGROUND
)


class Renderer:
    """Отрисовка игрового кадра"""
    
    def __init__(self, screen: pygame.Surface, camera: Camera):
        """
        Args:
            screen: Поверхность pygame для отрисовки
            camera: Камера для управления видимой областью
        """
        self.screen = screen
        self.camera = camera
        self.font = None
        self.small_font = None
        self._init_fonts()
    
    def _init_fonts(self) -> None:
        """Инициализировать шрифты"""
        try:
            self.font = pygame.font.Font(None, 24)
            self.small_font = pygame.font.Font(None, 16)
        except:
            # Fallback если шрифты не загрузились
            self.font = pygame.font.SysFont('arial', 24)
            self.small_font = pygame.font.SysFont('arial', 16)
    
    def render_frame(self, frame: Frame) -> None:
        """Отрисовать весь кадр (только видимую область)"""
        if not frame:
            return
        
        # Очистить экран
        self.screen.fill(BACKGROUND_COLOR)
        
        # Вычислить видимую область
        visible_area = self.camera.calculate_visible_area(frame.bombers)
        min_x, min_y, max_x, max_y = visible_area
        
        # Отрисовать сетку и статические объекты только в видимой области
        self._render_grid(visible_area)
        self._render_walls(frame.walls, visible_area)
        self._render_obstacles(frame.obstacles, visible_area)
        
        # Отрисовать динамические объекты только в видимой области
        self._render_bombs(frame.bombs, visible_area, frame)
        self._render_bombers(frame.bombers, visible_area)
        self._render_enemies(frame.enemies, visible_area)
        self._render_mobs(frame.mobs, visible_area)
    
    def _render_grid(self, visible_area: Tuple[int, int, int, int]) -> None:
        """Отрисовать сетку только в видимой области"""
        min_x, min_y, max_x, max_y = visible_area
        cell_size = self.camera.cell_size
        
        # Вертикальные линии
        for x in range(min_x, max_x + 2):
            screen_x, _ = self.camera.world_to_screen(x, min_y, visible_area)
            start_y = 0
            end_y = (max_y - min_y + 1) * cell_size
            pygame.draw.line(self.screen, GRID_COLOR, (screen_x, start_y), (screen_x, end_y), 1)
        
        # Горизонтальные линии
        for y in range(min_y, max_y + 2):
            _, screen_y = self.camera.world_to_screen(min_x, y, visible_area)
            start_x = 0
            end_x = (max_x - min_x + 1) * cell_size
            pygame.draw.line(self.screen, GRID_COLOR, (start_x, screen_y), (end_x, screen_y), 1)
    
    def _render_walls(self, walls: List[Tuple[int, int]], visible_area: Tuple[int, int, int, int]) -> None:
        """Отрисовать неразрушаемые стены только в видимой области"""
        cell_size = self.camera.cell_size
        screen_width, screen_height = self.screen.get_size()
        ui_height = 120  # Высота UI панели
        
        for x, y in walls:
            if self.camera.is_position_visible(x, y, visible_area):
                screen_x, screen_y = self.camera.world_to_screen(x, y, visible_area)
                
                # Проверяем, что стена попадает в видимую область экрана (исключая UI)
                if (screen_x + cell_size >= 0 and screen_x < screen_width and
                    screen_y + cell_size >= 0 and screen_y < screen_height - ui_height):
                    rect = pygame.Rect(
                        screen_x + 1,
                        screen_y + 1,
                        cell_size - 2,
                        cell_size - 2
                    )
                    pygame.draw.rect(self.screen, WALL, rect)
    
    def _render_obstacles(self, obstacles: List[Tuple[int, int]], visible_area: Tuple[int, int, int, int]) -> None:
        """Отрисовать разрушаемые препятствия только в видимой области"""
        cell_size = self.camera.cell_size
        screen_width, screen_height = self.screen.get_size()
        ui_height = 120  # Высота UI панели
        
        for x, y in obstacles:
            if self.camera.is_position_visible(x, y, visible_area):
                screen_x, screen_y = self.camera.world_to_screen(x, y, visible_area)
                
                # Проверяем, что препятствие попадает в видимую область экрана (исключая UI)
                if (screen_x + cell_size >= 0 and screen_x < screen_width and
                    screen_y + cell_size >= 0 and screen_y < screen_height - ui_height):
                    rect = pygame.Rect(
                        screen_x + 1,
                        screen_y + 1,
                        cell_size - 2,
                        cell_size - 2
                    )
                    pygame.draw.rect(self.screen, OBSTACLE, rect)
    
    def _render_bombs(self, bombs: list, visible_area: Tuple[int, int, int, int], frame: Optional[Frame] = None) -> None:
        """Отрисовать бомбы только в видимой области"""
        cell_size = self.camera.cell_size
        for bomb in bombs:
            x, y = bomb.pos
            if not self.camera.is_position_visible(x, y, visible_area):
                continue
            
            screen_x, screen_y = self.camera.world_to_screen(x, y, visible_area)
            center_x = screen_x + cell_size // 2
            center_y = screen_y + cell_size // 2
            radius = cell_size // 3
            
            # Отрисовать бомбу (круг)
            pygame.draw.circle(self.screen, BOMB_COLOR, (center_x, center_y), radius)
            
            # Отрисовать таймер
            timer_text = f"{bomb.timer:.1f}"
            text_surface = self.small_font.render(timer_text, True, BOMB_TEXT_COLOR)
            text_rect = text_surface.get_rect(center=(center_x, center_y))
            self.screen.blit(text_surface, text_rect)
            
            # Отрисовать область взрыва с учетом блокировки стенами
            # ВАЖНО: Стены блокируют взрыв, препятствия НЕ блокируют (взрыв проходит через них)
            if bomb.range > 0 and frame:
                # Получаем множества позиций стен и препятствий для быстрой проверки
                walls_set = set(frame.walls)
                obstacles_set = set(frame.obstacles)
                
                # Горизонтальная линия взрыва (влево и вправо)
                for direction in [-1, 1]:  # -1 = влево, 1 = вправо
                    for dx in range(1, bomb.range + 1):
                        exp_x = x + direction * dx
                        exp_y = y
                        
                        # Проверяем, не заблокирована ли эта клетка стеной
                        if (exp_x, exp_y) in walls_set:
                            break  # Стена блокирует взрыв дальше (стена взрывается, но взрыв не проходит)
                        
                        # Отрисовываем взрыв на этой позиции (даже если там препятствие)
                        if self.camera.is_position_visible(exp_x, exp_y, visible_area):
                            exp_screen_x, _ = self.camera.world_to_screen(exp_x, exp_y, visible_area)
                            exp_center_x = exp_screen_x + cell_size // 2
                            # Отрисовываем взрыв поверх препятствия (если оно там есть)
                            pygame.draw.circle(
                                self.screen,
                                BOMB_EXPLOSION_RANGE,
                                (exp_center_x, center_y),
                                3,
                                1
                            )
                        
                        # Препятствия НЕ блокируют взрыв - взрыв проходит через них
                        # (препятствия остаются, но на них видна проекция взрыва)
                
                # Вертикальная линия взрыва (вверх и вниз)
                for direction in [-1, 1]:  # -1 = вверх, 1 = вниз
                    for dy in range(1, bomb.range + 1):
                        exp_x = x
                        exp_y = y + direction * dy
                        
                        # Проверяем, не заблокирована ли эта клетка стеной
                        if (exp_x, exp_y) in walls_set:
                            break  # Стена блокирует взрыв дальше (стена взрывается, но взрыв не проходит)
                        
                        # Отрисовываем взрыв на этой позиции (даже если там препятствие)
                        if self.camera.is_position_visible(exp_x, exp_y, visible_area):
                            _, exp_screen_y = self.camera.world_to_screen(exp_x, exp_y, visible_area)
                            exp_center_y = exp_screen_y + cell_size // 2
                            # Отрисовываем взрыв поверх препятствия (если оно там есть)
                            pygame.draw.circle(
                                self.screen,
                                BOMB_EXPLOSION_RANGE,
                                (center_x, exp_center_y),
                                3,
                                1
                            )
                        
                        # Препятствия НЕ блокируют взрыв - взрыв проходит через них
                        # (препятствия остаются, но на них видна проекция взрыва)
    
    def _render_bombers(self, bombers: list, visible_area: Tuple[int, int, int, int]) -> None:
        """Отрисовать наших юнитов только в видимой области"""
        cell_size = self.camera.cell_size
        for i, bomber in enumerate(bombers):
            if not bomber.alive:
                continue
            
            x, y = bomber.pos
            if not self.camera.is_position_visible(x, y, visible_area):
                continue
            
            screen_x, screen_y = self.camera.world_to_screen(x, y, visible_area)
            center_x = screen_x + cell_size // 2
            center_y = screen_y + cell_size // 2
            
            # Выбираем цвет по индексу
            color = BOMBER_COLORS[i % len(BOMBER_COLORS)]
            
            # Отрисовать юнита (квадрат)
            size = cell_size // 2
            rect = pygame.Rect(
                center_x - size // 2,
                center_y - size // 2,
                size,
                size
            )
            pygame.draw.rect(self.screen, color, rect)
            pygame.draw.rect(self.screen, (0, 0, 0), rect, 2)  # Обводка
    
    def _render_enemies(self, enemies: list, visible_area: Tuple[int, int, int, int]) -> None:
        """Отрисовать вражеских юнитов только в видимой области"""
        cell_size = self.camera.cell_size
        for enemy in enemies:
            x, y = enemy.pos
            if not self.camera.is_position_visible(x, y, visible_area):
                continue
            
            screen_x, screen_y = self.camera.world_to_screen(x, y, visible_area)
            center_x = screen_x + cell_size // 2
            center_y = screen_y + cell_size // 2
            
            # Отрисовать врага (треугольник)
            points = [
                (center_x, center_y - cell_size // 3),
                (center_x - cell_size // 3, center_y + cell_size // 3),
                (center_x + cell_size // 3, center_y + cell_size // 3)
            ]
            pygame.draw.polygon(self.screen, ENEMY_COLOR, points)
            pygame.draw.polygon(self.screen, (0, 0, 0), points, 2)  # Обводка
    
    def _render_mobs(self, mobs: list, visible_area: Tuple[int, int, int, int]) -> None:
        """Отрисовать мобов только в видимой области"""
        cell_size = self.camera.cell_size
        for mob in mobs:
            x, y = mob.pos
            if not self.camera.is_position_visible(x, y, visible_area):
                continue
            
            screen_x, screen_y = self.camera.world_to_screen(x, y, visible_area)
            center_x = screen_x + cell_size // 2
            center_y = screen_y + cell_size // 2
            
            # Отрисовать моба (призрак - овал)
            radius = cell_size // 3
            pygame.draw.ellipse(
                self.screen,
                MOB_COLOR,
                (center_x - radius, center_y - radius, radius * 2, radius * 2)
            )
            pygame.draw.ellipse(
                self.screen,
                (0, 0, 0),
                (center_x - radius, center_y - radius, radius * 2, radius * 2),
                2
            )
    
    def render_ui(
        self,
        current_frame: int,
        total_frames: int,
        is_playing: bool,
        playback_speed: float,
        frame: Optional[Frame] = None
    ) -> None:
        """Отрисовать UI панель с информацией"""
        screen_width, screen_height = self.screen.get_size()
        
        # Создаем поверхность для UI
        ui_height = 120
        ui_surface = pygame.Surface((screen_width, ui_height))
        ui_surface.fill(UI_BACKGROUND)
        
        y_offset = 5
        line_height = 22
        
        # Левая колонка - основная информация
        x_left = 10
        
        # Информация о кадре
        frame_text = f"Кадр: {current_frame + 1}/{total_frames}"
        text_surface = self.font.render(frame_text, True, TEXT_COLOR)
        ui_surface.blit(text_surface, (x_left, y_offset))
        
        # Статус воспроизведения
        status = "[>] Воспроизведение" if is_playing else "[||] Пауза"
        status_surface = self.font.render(status, True, TEXT_COLOR)
        ui_surface.blit(status_surface, (x_left, y_offset + line_height))
        
        # Количество объектов каждого типа
        if frame:
            objects_info = []
            objects_info.append(f"Стены: {len(frame.walls)}")
            objects_info.append(f"Препятствия: {len(frame.obstacles)}")
            objects_info.append(f"Бомбы: {len(frame.bombs)}")
            alive_bombers = sum(1 for b in frame.bombers if b.alive)
            objects_info.append(f"Наши юниты: {alive_bombers}/{len(frame.bombers)}")
            objects_info.append(f"Враги: {len(frame.enemies)}")
            objects_info.append(f"Мобы: {len(frame.mobs)}")
            
            info_text = " | ".join(objects_info)
            info_surface = self.small_font.render(info_text, True, TEXT_COLOR)
            ui_surface.blit(info_surface, (x_left, y_offset + line_height * 2))
        
        # Правая колонка - настройки
        x_right = screen_width - 200
        
        # Зум
        zoom_text = f"Зум: {self.camera.zoom_level:.1f}x"
        zoom_surface = self.small_font.render(zoom_text, True, TEXT_COLOR)
        ui_surface.blit(zoom_surface, (x_right, y_offset))
        
        # Скорость воспроизведения
        speed_text = f"Скорость: {playback_speed:.1f} кадр/сек"
        speed_surface = self.small_font.render(speed_text, True, TEXT_COLOR)
        ui_surface.blit(speed_surface, (x_right, y_offset + line_height))
        
        # Управление - разбиваем на две строки
        controls_line1 = "Space: Play/Pause | A/D: Навигация | +/-: Зум | R: Сброс"
        controls_line2 = "Колесо мыши: Зум | Page Up/Down: Скорость | ESC: Выход"
        
        controls_surface1 = self.small_font.render(controls_line1, True, TEXT_COLOR)
        controls_surface2 = self.small_font.render(controls_line2, True, TEXT_COLOR)
        
        # Размещаем управление внизу UI
        controls_y = y_offset + line_height * 3 + 5
        ui_surface.blit(controls_surface1, (x_left, controls_y))
        ui_surface.blit(controls_surface2, (x_left, controls_y + line_height))
        
        # Отображаем UI внизу экрана
        self.screen.blit(ui_surface, (0, screen_height - ui_height))

