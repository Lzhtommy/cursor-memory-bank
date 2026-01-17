"""日志模块测试"""

import logging
import tempfile
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from config import LoggingConfig
from logger import setup_logging, get_logger


class TestSetupLogging:
    """日志设置测试"""
    
    def test_setup_default_logging(self):
        """测试默认日志配置"""
        logger = setup_logging()
        assert logger.name == "mock_nest"
        assert logger.level == logging.INFO
        assert len(logger.handlers) >= 1
    
    def test_setup_custom_level(self):
        """测试自定义日志级别"""
        config = LoggingConfig(level="DEBUG")
        logger = setup_logging(config)
        assert logger.level == logging.DEBUG
    
    def test_setup_file_logging(self):
        """测试文件日志"""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "test.log"
            config = LoggingConfig(file=str(log_file))
            logger = setup_logging(config)
            
            # 应该有控制台和文件两个处理器
            assert len(logger.handlers) >= 2
            
            # 写入日志
            logger.info("Test message")
            
            # 验证文件存在
            assert log_file.exists()


class TestGetLogger:
    """获取日志记录器测试"""
    
    def test_get_logger(self):
        """测试获取子日志记录器"""
        logger = get_logger("test_module")
        assert logger.name == "mock_nest.test_module"
    
    def test_logger_hierarchy(self):
        """测试日志记录器层级"""
        parent = setup_logging()
        child = get_logger("child")
        
        # 子记录器应该继承父记录器的配置
        assert child.parent.name == "mock_nest"
