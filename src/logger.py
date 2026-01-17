"""日志模块

提供统一的日志配置和管理
"""

import logging
import sys
from pathlib import Path
from typing import Optional

from .config import LoggingConfig


def setup_logging(config: Optional[LoggingConfig] = None) -> logging.Logger:
    """配置日志系统
    
    Args:
        config: 日志配置，如果不指定则使用默认配置
    
    Returns:
        logging.Logger: 根日志记录器
    """
    if config is None:
        config = LoggingConfig()
    
    # 获取日志级别
    level = getattr(logging, config.level.upper(), logging.INFO)
    
    # 创建格式化器
    formatter = logging.Formatter(config.format)
    
    # 获取根日志记录器
    root_logger = logging.getLogger("mock_nest")
    root_logger.setLevel(level)
    
    # 清除已有的处理器
    root_logger.handlers.clear()
    
    # 添加控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # 如果配置了文件日志，添加文件处理器
    if config.file:
        file_path = Path(config.file)
        # 确保目录存在
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(
            file_path, encoding="utf-8"
        )
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    
    return root_logger


def get_logger(name: str) -> logging.Logger:
    """获取指定名称的日志记录器
    
    Args:
        name: 日志记录器名称，通常使用模块名
    
    Returns:
        logging.Logger: 日志记录器
    """
    return logging.getLogger(f"mock_nest.{name}")
