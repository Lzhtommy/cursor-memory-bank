"""OSD生成器测试"""

import pytest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from state_manager import StateManager
from osd_generator import OSDGenerator


class TestOSDGenerator:
    """OSD生成器测试"""
    
    @pytest.fixture(autouse=True)
    def reset_singleton(self):
        """每个测试前重置单例"""
        StateManager.reset_instance()
        yield
        StateManager.reset_instance()
    
    @pytest.fixture
    def generator(self):
        """OSD生成器fixture"""
        state_manager = StateManager("TEST_GATEWAY", "TEST_DRONE")
        return OSDGenerator(state_manager, "TEST_GATEWAY")
    
    def test_generate_dock_osd(self, generator):
        """TC_OSD_001: 生成机巢OSD"""
        osd = generator.generate_dock_osd()
        
        assert osd is not None
        assert "bid" in osd
        assert "tid" in osd
        assert "timestamp" in osd
        assert "gateway" in osd
        assert "data" in osd
    
    def test_generate_drone_osd(self, generator):
        """TC_OSD_002: 生成无人机OSD"""
        osd = generator.generate_drone_osd()
        
        assert osd is not None
        assert "bid" in osd
        assert "tid" in osd
        assert "timestamp" in osd
        assert "gateway" in osd
        assert "data" in osd
    
    def test_osd_has_required_fields(self, generator):
        """TC_OSD_003: OSD包含必要字段"""
        dock_osd = generator.generate_dock_osd()
        drone_osd = generator.generate_drone_osd()
        
        # 机巢OSD字段
        assert "cover_state" in dock_osd["data"]
        assert "drone_in_dock" in dock_osd["data"]
        assert "flighttask_step_code" in dock_osd["data"]
        
        # 无人机OSD字段
        assert "latitude" in drone_osd["data"]
        assert "longitude" in drone_osd["data"]
        assert "height" in drone_osd["data"]
        assert "battery" in drone_osd["data"]
    
    def test_osd_timestamp_correct(self, generator):
        """TC_OSD_004: OSD时间戳正确"""
        import time
        
        before = int(time.time() * 1000)
        osd = generator.generate_dock_osd()
        after = int(time.time() * 1000)
        
        assert before <= osd["timestamp"] <= after
    
    def test_osd_position_info(self, generator):
        """TC_OSD_005: OSD包含位置信息"""
        dock_osd = generator.generate_dock_osd()
        drone_osd = generator.generate_drone_osd()
        
        # 机巢位置
        assert "latitude" in dock_osd["data"]
        assert "longitude" in dock_osd["data"]
        assert "height" in dock_osd["data"]
        
        # 无人机位置
        assert "latitude" in drone_osd["data"]
        assert "longitude" in drone_osd["data"]
        assert "height" in drone_osd["data"]
    
    def test_osd_battery_info(self, generator):
        """TC_OSD_006: OSD包含电池信息"""
        dock_osd = generator.generate_dock_osd()
        drone_osd = generator.generate_drone_osd()
        
        # 机巢充电状态
        assert "drone_charge_state" in dock_osd["data"]
        assert "capacity_percent" in dock_osd["data"]["drone_charge_state"]
        
        # 无人机电池
        assert "battery" in drone_osd["data"]
        assert "capacity_percent" in drone_osd["data"]["battery"]
    
    def test_dock_osd_specific_fields(self, generator):
        """TC_OSD_007: 机巢OSD特有字段"""
        osd = generator.generate_dock_osd()
        data = osd["data"]
        
        assert "cover_state" in data
        assert "drone_in_dock" in data
        assert "emergency_stop_state" in data
        assert "environment_temperature" in data
        assert "environment_humidity" in data
    
    def test_drone_osd_specific_fields(self, generator):
        """TC_OSD_008: 无人机OSD特有字段"""
        osd = generator.generate_drone_osd()
        data = osd["data"]
        
        assert "cameras" in data
        assert "attitude_head" in data
        assert "attitude_pitch" in data
        assert "attitude_roll" in data
        assert "mode_code" in data
    
    def test_osd_reflects_state_changes(self, generator):
        """TC_OSD_003: OSD数据反映状态变化"""
        # 获取初始OSD
        osd1 = generator.generate_dock_osd()
        assert osd1["data"]["cover_state"] == 0
        
        # 修改状态
        generator.state_manager.set_cover_state(True)
        
        # 获取新OSD
        osd2 = generator.generate_dock_osd()
        assert osd2["data"]["cover_state"] == 1
    
    def test_osd_unique_ids(self, generator):
        """测试每次生成的bid/tid唯一"""
        osd1 = generator.generate_dock_osd()
        osd2 = generator.generate_dock_osd()
        
        assert osd1["bid"] != osd2["bid"]
        assert osd1["tid"] != osd2["tid"]
