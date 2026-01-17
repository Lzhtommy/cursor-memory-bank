"""航线管理处理器测试"""

import pytest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "src"))

from state_manager import StateManager
from handlers.flight_task_handlers import (
    FlighttaskPrepareHandler,
    FlighttaskExecuteHandler,
    ReturnHomeHandler,
    FlighttaskPauseHandler,
    FlighttaskRecoveryHandler,
    FlighttaskUndoHandler,
    ReturnHomeCancelHandler,
    FlightTaskPoiHandler,
    CancelFlightTaskPoiHandler,
)


class TestFlightTaskHandlers:
    """航线管理处理器测试"""
    
    @pytest.fixture(autouse=True)
    def reset_singleton(self):
        """重置单例"""
        StateManager.reset_instance()
        yield
        StateManager.reset_instance()
    
    @pytest.fixture
    def state_manager(self):
        """状态管理器fixture"""
        return StateManager("TEST_GATEWAY", "TEST_DRONE")
    
    def test_flighttask_prepare(self, state_manager):
        """TC_FT_001: flighttask_prepare处理"""
        handler = FlighttaskPrepareHandler("TEST_GATEWAY", state_manager)
        message = {
            "bid": "test-bid",
            "tid": "test-tid",
            "method": "flighttask_prepare",
            "data": {"flight_id": "flight-001"}
        }
        
        response = handler.handle(message)
        
        assert response["data"]["result"] == 0
        assert state_manager.get_dock_state().flighttask_step_code == 5
    
    def test_flighttask_execute(self, state_manager):
        """TC_FT_002: flighttask_execute处理"""
        handler = FlighttaskExecuteHandler("TEST_GATEWAY", state_manager)
        message = {
            "bid": "test-bid",
            "tid": "test-tid",
            "method": "flighttask_execute",
            "data": {"flight_id": "flight-001"}
        }
        
        response = handler.handle(message)
        
        assert response["data"]["result"] == 0
        # 验证状态更新
        dock_state = state_manager.get_dock_state()
        assert dock_state.flighttask_step_code == 20  # 触发执行
        assert dock_state.cover_state == 1  # 开盖
        assert dock_state.drone_in_dock == 0  # 无人机离巢
    
    def test_return_home(self, state_manager):
        """TC_FT_003: return_home处理"""
        handler = ReturnHomeHandler("TEST_GATEWAY", state_manager)
        message = {
            "bid": "test-bid",
            "tid": "test-tid",
            "method": "return_home",
            "data": {}
        }
        
        response = handler.handle(message)
        
        assert response["data"]["result"] == 0
        assert "output" in response["data"]
        assert response["data"]["output"]["status"] == "in_progress"
    
    def test_flighttask_pause(self, state_manager):
        """TC_FT_004: flighttask_pause处理"""
        handler = FlighttaskPauseHandler("TEST_GATEWAY", state_manager)
        message = {
            "bid": "test-bid",
            "tid": "test-tid",
            "method": "flighttask_pause",
            "data": {}
        }
        
        response = handler.handle(message)
        assert response["data"]["result"] == 0
    
    def test_flighttask_recovery(self, state_manager):
        """TC_FT_005: flighttask_recovery处理"""
        handler = FlighttaskRecoveryHandler("TEST_GATEWAY", state_manager)
        message = {
            "bid": "test-bid",
            "tid": "test-tid",
            "method": "flighttask_recovery",
            "data": {}
        }
        
        response = handler.handle(message)
        assert response["data"]["result"] == 0
    
    def test_flighttask_undo(self, state_manager):
        """TC_FT_006: flighttask_undo处理"""
        handler = FlighttaskUndoHandler("TEST_GATEWAY", state_manager)
        message = {
            "bid": "test-bid",
            "tid": "test-tid",
            "method": "flighttask_undo",
            "data": {"flight_ids": ["flight-001", "flight-002"]}
        }
        
        response = handler.handle(message)
        assert response["data"]["result"] == 0
    
    def test_return_home_cancel(self, state_manager):
        """TC_FT_007: return_home_cancel处理"""
        handler = ReturnHomeCancelHandler("TEST_GATEWAY", state_manager)
        message = {
            "bid": "test-bid",
            "tid": "test-tid",
            "method": "return_home_cancel",
            "data": {}
        }
        
        response = handler.handle(message)
        assert response["data"]["result"] == 0
    
    def test_flight_task_poi(self, state_manager):
        """TC_FT_008: flight_task_poi处理"""
        handler = FlightTaskPoiHandler("TEST_GATEWAY", state_manager)
        message = {
            "bid": "test-bid",
            "tid": "test-tid",
            "method": "flight_task_poi",
            "data": {
                "id": 1001,
                "type": 1,
                "lat": 23.0,
                "lon": 113.0,
                "alt": 100
            }
        }
        
        response = handler.handle(message)
        assert response["data"]["result"] == 0
    
    def test_cancel_flight_task_poi(self, state_manager):
        """TC_FT_009: cancel_flight_task_poi处理"""
        handler = CancelFlightTaskPoiHandler("TEST_GATEWAY", state_manager)
        message = {
            "bid": "test-bid",
            "tid": "test-tid",
            "method": "cancel_flight_task_poi",
            "data": {}
        }
        
        response = handler.handle(message)
        assert response["data"]["result"] == 0
