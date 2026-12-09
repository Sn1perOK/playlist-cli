"""playlist-cli - пакет для фильтрации и анализа музыкальных плейлистов."""

__version__ = "1.0.0"

from .analyzers import Playlist
from .pipeline import MusicPipeline
from .logger import setup_logging

__all__ = ["Playlist", "MusicPipeline", "setup_logging", "__version__"]