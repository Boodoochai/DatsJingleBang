"""Система камеры для отображения видимой области"""

from typing import Tuple, List, Optional


class Camera:
    """Камера для управления видимой областью и зумом"""
    
    # Радиус видимости юнита (в клетках)
    # Это реальный радиус видимости в игре - юнит видит клетки в радиусе 5 от своей позиции
    # Система создает прямоугольную область вокруг позиций всех живых бомберов
    # и показывает только объекты в этой области (то, что реально видно юнитам)
    VISIBILITY_RADIUS = 5  # Радиус видимости юнита в игре
    
    def __init__(self, base_cell_size: int = 20):
        """
        Args:
            base_cell_size: Базовый размер клетки в пикселях
        """
        self.base_cell_size = base_cell_size
        self.cell_size = base_cell_size
        self.zoom_level = 1.0
        self.min_zoom = 0.5
        self.max_zoom = 3.0
        self.zoom_step = 0.1
        
        # Смещение камеры (в клетках карты)
        self.offset_x = 0
        self.offset_y = 0
    
    def calculate_visible_area(self, bombers: List) -> Tuple[int, int, int, int]:
        """
        Вычислить видимую область на основе позиций живых юнитов
        
        Видимость определяется позициями бомберов - каждый юнит видит клетки
        в радиусе VISIBILITY_RADIUS (5 клеток) от своей позиции.
        Метод создает прямоугольную область, которая охватывает все видимые
        клетки всех живых бомберов.
        
        Args:
            bombers: Список наших юнитов
            
        Returns:
            (min_x, min_y, max_x, max_y) - границы видимой области в клетках
        """
        if not bombers:
            # Если список пустой, возвращаем область вокруг (0, 0)
            return (
                -self.VISIBILITY_RADIUS,
                -self.VISIBILITY_RADIUS,
                self.VISIBILITY_RADIUS,
                self.VISIBILITY_RADIUS
            )
        
        alive_bombers = [b for b in bombers if b.alive]
        
        if not alive_bombers:
            # Если нет живых юнитов, используем позиции всех бомберов (включая мертвых)
            # для определения видимой области
            all_bombers = bombers
        else:
            all_bombers = alive_bombers
        
        # Находим минимальные и максимальные координаты с учетом радиуса видимости
        min_x = float('inf')
        min_y = float('inf')
        max_x = float('-inf')
        max_y = float('-inf')
        
        for bomber in all_bombers:
            if not hasattr(bomber, 'pos') or not bomber.pos:
                continue
            x, y = bomber.pos
            # Проверяем, что координаты валидны
            if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
                continue
            min_x = min(min_x, x - self.VISIBILITY_RADIUS)
            min_y = min(min_y, y - self.VISIBILITY_RADIUS)
            max_x = max(max_x, x + self.VISIBILITY_RADIUS)
            max_y = max(max_y, y + self.VISIBILITY_RADIUS)
        
        # Если все координаты остались бесконечными, возвращаем область вокруг (0, 0)
        if min_x == float('inf') or min_y == float('inf'):
            return (
                -self.VISIBILITY_RADIUS,
                -self.VISIBILITY_RADIUS,
                self.VISIBILITY_RADIUS,
                self.VISIBILITY_RADIUS
            )
        
        # Добавляем небольшой отступ
        padding = 2
        min_x = int(min_x) - padding
        min_y = int(min_y) - padding
        max_x = int(max_x) + padding
        max_y = int(max_y) + padding
        
        return (min_x, min_y, max_x, max_y)
    
    def is_position_visible(self, x: int, y: int, visible_area: Tuple[int, int, int, int]) -> bool:
        """Проверить, находится ли позиция в видимой области"""
        min_x, min_y, max_x, max_y = visible_area
        return min_x <= x <= max_x and min_y <= y <= max_y
    
    def zoom_in(self) -> None:
        """Увеличить зум"""
        self.zoom_level = min(self.zoom_level + self.zoom_step, self.max_zoom)
        self.cell_size = int(self.base_cell_size * self.zoom_level)
    
    def zoom_out(self) -> None:
        """Уменьшить зум"""
        self.zoom_level = max(self.zoom_level - self.zoom_step, self.min_zoom)
        self.cell_size = int(self.base_cell_size * self.zoom_level)
    
    def set_zoom(self, zoom: float) -> None:
        """Установить уровень зума"""
        self.zoom_level = max(self.min_zoom, min(zoom, self.max_zoom))
        self.cell_size = int(self.base_cell_size * self.zoom_level)
    
    def world_to_screen(self, world_x: int, world_y: int, visible_area: Tuple[int, int, int, int]) -> Tuple[int, int]:
        """
        Преобразовать координаты мира в координаты экрана
        
        Args:
            world_x, world_y: Координаты в мире (клетки карты)
            visible_area: Видимая область
            
        Returns:
            (screen_x, screen_y) - координаты на экране
        """
        min_x, min_y, _, _ = visible_area
        screen_x = (world_x - min_x) * self.cell_size
        screen_y = (world_y - min_y) * self.cell_size
        return (screen_x, screen_y)
    
    def get_required_window_size(self, visible_area: Tuple[int, int, int, int], ui_height: int = 80) -> Tuple[int, int]:
        """
        Вычислить требуемый размер окна для видимой области
        
        Args:
            visible_area: Видимая область (min_x, min_y, max_x, max_y)
            ui_height: Высота UI панели в пикселях
            
        Returns:
            (width, height) - размер окна в пикселях
        """
        min_x, min_y, max_x, max_y = visible_area
        width = (max_x - min_x + 1) * self.cell_size
        height = (max_y - min_y + 1) * self.cell_size + ui_height
        return (width, height)

