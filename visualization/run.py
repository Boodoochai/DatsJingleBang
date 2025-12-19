"""Простой скрипт для запуска визуализатора"""

import sys
import os

# Добавляем родительскую директорию в путь для импортов
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from visualization.main import main

if __name__ == "__main__":
    main()

