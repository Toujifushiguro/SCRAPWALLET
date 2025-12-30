#!/usr/bin/env python3
"""Точка входа в приложение"""
import sys
import os

# Добавляем путь к src в PYTHONPATH
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from presentation.cli import main

if __name__ == "__main__":
    main()
