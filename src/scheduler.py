"""定时任务调度模块

负责OSD数据的定时上报。
"""

import asyncio
import time
from typing import Callable, Optional

from .logger import get_logger

logger = get_logger("scheduler")


class OSDScheduler:
    """OSD定时调度器
    
    以配置的频率定时触发OSD生成和发布。
    """
    
    def __init__(
        self,
        osd_generator,
        publish_callback: Callable[[dict], bool],
        frequency: int = 1,
    ):
        """初始化调度器
        
        Args:
            osd_generator: OSD生成器实例
            publish_callback: 发布回调函数，接收OSD数据并发布
            frequency: OSD上报频率（Hz），范围1-30
        """
        self.osd_generator = osd_generator
        self.publish_callback = publish_callback
        self.frequency = max(1, min(30, frequency))  # 限制在1-30Hz
        
        self._running = False
        self._task: Optional[asyncio.Task] = None
        
        logger.info(f"OSD调度器初始化: frequency={self.frequency}Hz")
    
    @property
    def is_running(self) -> bool:
        """是否正在运行"""
        return self._running
    
    async def start(self) -> None:
        """启动定时任务"""
        if self._running:
            logger.warning("OSD调度器已在运行")
            return
        
        self._running = True
        self._task = asyncio.create_task(self._run_loop())
        logger.info("OSD调度器已启动")
    
    async def stop(self) -> None:
        """停止定时任务"""
        if not self._running:
            return
        
        self._running = False
        
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None
        
        logger.info("OSD调度器已停止")
    
    async def _run_loop(self) -> None:
        """定时任务主循环"""
        interval = 1.0 / self.frequency
        
        while self._running:
            start_time = time.time()
            
            try:
                # 生成并发布机巢OSD
                dock_osd = self.osd_generator.generate_dock_osd()
                self.publish_callback(dock_osd)
                
                # 生成并发布无人机OSD
                drone_osd = self.osd_generator.generate_drone_osd()
                self.publish_callback(drone_osd)
                
            except Exception as e:
                logger.error(f"OSD生成/发布异常: {e}")
            
            # 计算下次执行的等待时间
            elapsed = time.time() - start_time
            wait_time = max(0, interval - elapsed)
            
            if wait_time > 0:
                await asyncio.sleep(wait_time)
            else:
                logger.warning(f"OSD处理时间超过间隔: {elapsed:.3f}s > {interval:.3f}s")


class SyncOSDScheduler:
    """同步版OSD调度器
    
    使用线程定时器实现，适用于非asyncio环境。
    """
    
    def __init__(
        self,
        osd_generator,
        publish_callback: Callable[[dict], bool],
        frequency: int = 1,
    ):
        """初始化调度器
        
        Args:
            osd_generator: OSD生成器实例
            publish_callback: 发布回调函数
            frequency: OSD上报频率（Hz）
        """
        import threading
        
        self.osd_generator = osd_generator
        self.publish_callback = publish_callback
        self.frequency = max(1, min(30, frequency))
        
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        
        logger.info(f"同步OSD调度器初始化: frequency={self.frequency}Hz")
    
    @property
    def is_running(self) -> bool:
        """是否正在运行"""
        return self._running
    
    def start(self) -> None:
        """启动定时任务"""
        import threading
        
        if self._running:
            logger.warning("OSD调度器已在运行")
            return
        
        self._running = True
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
        logger.info("同步OSD调度器已启动")
    
    def stop(self) -> None:
        """停止定时任务"""
        if not self._running:
            return
        
        self._running = False
        self._stop_event.set()
        
        if self._thread:
            self._thread.join(timeout=2.0)
            self._thread = None
        
        logger.info("同步OSD调度器已停止")
    
    def _run_loop(self) -> None:
        """定时任务主循环"""
        interval = 1.0 / self.frequency
        
        while self._running and not self._stop_event.is_set():
            start_time = time.time()
            
            try:
                # 生成并发布机巢OSD
                dock_osd = self.osd_generator.generate_dock_osd()
                self.publish_callback(dock_osd)
                
                # 生成并发布无人机OSD
                drone_osd = self.osd_generator.generate_drone_osd()
                self.publish_callback(drone_osd)
                
            except Exception as e:
                logger.error(f"OSD生成/发布异常: {e}")
            
            # 计算下次执行的等待时间
            elapsed = time.time() - start_time
            wait_time = max(0, interval - elapsed)
            
            if wait_time > 0:
                self._stop_event.wait(wait_time)
