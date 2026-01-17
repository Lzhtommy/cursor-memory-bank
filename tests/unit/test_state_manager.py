"""状态管理器测试"""

import pytest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from state_manager import StateManager, DockState, DroneState


class TestDockState:
    """机巢状态测试"""
    
    def test_default_values(self):
        """测试默认值"""
        state = DockState()
        assert state.cover_state == 0
        assert state.drone_in_dock == 1
        assert state.flighttask_step_code == 5
        assert state.drc_state == 0
    
    def test_custom_values(self):
        """测试自定义值"""
        state = DockState(cover_state=1, drone_in_dock=0)
        assert state.cover_state == 1
        assert state.drone_in_dock == 0


class TestDroneState:
    """无人机状态测试"""
    
    def test_default_values(self):
        """测试默认值"""
        state = DroneState()
        assert state.latitude == 23.035841
        assert state.longitude == 114.230255
        assert state.battery_percent == 100
        assert state.mode_code == 0
    
    def test_gimbal_defaults(self):
        """测试云台默认值"""
        state = DroneState()
        assert state.gimbal_pitch == 0.0
        assert state.gimbal_roll == 0.0
        assert state.gimbal_yaw == 0.0


class TestStateManager:
    """状态管理器测试"""
    
    @pytest.fixture(autouse=True)
    def reset_singleton(self):
        """每个测试前重置单例"""
        StateManager.reset_instance()
        yield
        StateManager.reset_instance()
    
    def test_create_manager(self):
        """TC_STM_001: 初始化状态"""
        manager = StateManager("GATEWAY_SN", "DRONE_SN")
        assert manager.gateway_sn == "GATEWAY_SN"
        assert manager.drone_sn == "DRONE_SN"
    
    def test_singleton(self):
        """测试单例模式"""
        manager1 = StateManager("GATEWAY_SN_1")
        manager2 = StateManager("GATEWAY_SN_2")
        assert manager1 is manager2
        # 第一次初始化的值应该保留
        assert manager1.gateway_sn == "GATEWAY_SN_1"
    
    def test_get_dock_state(self):
        """TC_STM_002: 获取机巢状态"""
        manager = StateManager()
        state = manager.get_dock_state()
        
        assert isinstance(state, DockState)
        assert state.cover_state == 0
    
    def test_get_drone_state(self):
        """TC_STM_003: 获取无人机状态"""
        manager = StateManager()
        state = manager.get_drone_state()
        
        assert isinstance(state, DroneState)
        assert state.mode_code == 0
    
    def test_update_dock_state(self):
        """TC_STM_004: 更新机巢状态"""
        manager = StateManager()
        
        manager.update_dock_state(cover_state=1, drone_in_dock=0)
        
        state = manager.get_dock_state()
        assert state.cover_state == 1
        assert state.drone_in_dock == 0
    
    def test_update_drone_state(self):
        """TC_STM_005: 更新无人机状态"""
        manager = StateManager()
        
        manager.update_drone_state(
            latitude=23.1,
            longitude=114.2,
            battery_percent=80
        )
        
        state = manager.get_drone_state()
        assert state.latitude == 23.1
        assert state.longitude == 114.2
        assert state.battery_percent == 80
    
    def test_set_drone_in_dock(self):
        """TC_STM_006: 设置无人机在巢状态"""
        manager = StateManager()
        
        manager.set_drone_in_dock(False)
        assert manager.get_dock_state().drone_in_dock == 0
        
        manager.set_drone_in_dock(True)
        assert manager.get_dock_state().drone_in_dock == 1
    
    def test_set_flight_task_step(self):
        """TC_STM_007: 设置任务状态"""
        manager = StateManager()
        
        manager.set_flight_task_step(20)
        assert manager.get_dock_state().flighttask_step_code == 20
    
    def test_set_drc_mode(self):
        """测试设置DRC模式"""
        manager = StateManager()
        
        manager.set_drc_mode(True)
        assert manager.get_dock_state().drc_state == 1
        
        manager.set_drc_mode(False)
        assert manager.get_dock_state().drc_state == 0
    
    def test_set_gimbal_angle(self):
        """测试设置云台角度"""
        manager = StateManager()
        
        manager.set_gimbal_angle(pitch=-45.0, yaw=90.0)
        
        state = manager.get_drone_state()
        assert state.gimbal_pitch == -45.0
        assert state.gimbal_yaw == 90.0
    
    def test_get_state_returns_copy(self):
        """测试获取状态返回副本"""
        manager = StateManager()
        
        state1 = manager.get_dock_state()
        state1.cover_state = 99
        
        state2 = manager.get_dock_state()
        assert state2.cover_state == 0  # 原始值不变
    
    def test_reset_to_idle(self):
        """测试重置到空闲状态"""
        manager = StateManager()
        
        # 修改状态
        manager.update_dock_state(cover_state=1, drone_in_dock=0)
        manager.update_drone_state(mode_code=2, battery_percent=50)
        
        # 重置
        manager.reset_to_idle()
        
        # 验证重置
        dock = manager.get_dock_state()
        drone = manager.get_drone_state()
        
        assert dock.cover_state == 0
        assert dock.drone_in_dock == 1
        assert drone.mode_code == 0
        assert drone.battery_percent == 100
