# -*- coding: utf-8 -*-
"""
配置文件：系统参数配置
"""

import numpy as np

class SystemConfig:
    """系统配置参数"""
    
    def __init__(self):
        # 时间参数
        self.day_ahead_timestep = 1.0  # 日前调度步长：1小时
        self.intraday_timestep = 0.5   # 日内调度步长：30分钟 = 0.5小时
        self.realtime_timestep = 0.25  # 实时调度步长：15分钟 = 0.25小时
        
        self.day_ahead_periods = 24    # 日前调度周期数：24小时
        self.intraday_periods = 48     # 日内调度周期数：48个30分钟
        self.realtime_periods = 96     # 实时调度周期数：96个15分钟
        
        # 网络参数
        self.num_buses = 33            # 节点数量（IEEE 33节点系统）
        self.num_branches = 32         # 支路数量
        self.base_voltage = 12.66      # 基准电压 kV
        self.base_power = 10000        # 基准功率 kW
        
        # 电压约束
        self.voltage_min = 0.95        # 最小电压标幺值
        self.voltage_max = 1.05        # 最大电压标幺值
        
        # 风光发电参数
        self.num_wind = 2              # 风电机组数量
        self.num_pv = 2                # 光伏机组数量
        self.wind_capacity = np.array([800, 600])  # 风电容量 kW
        self.pv_capacity = np.array([500, 400])    # 光伏容量 kW
        
        # 风光成本参数（元/kWh）
        self.wind_cost = 0.35          # 风电成本
        self.pv_cost = 0.40            # 光伏成本
        
        # 储能参数
        self.num_ess = 2               # 储能系统数量
        self.ess_capacity = np.array([1000, 800])     # 储能容量 kWh
        self.ess_power_max = np.array([500, 400])     # 储能最大功率 kW
        self.ess_soc_min = 0.2         # 最小SOC
        self.ess_soc_max = 0.9         # 最大SOC
        self.ess_soc_init = 0.5        # 初始SOC
        self.ess_charge_eff = 0.95     # 充电效率
        self.ess_discharge_eff = 0.95  # 放电效率
        
        # 电动汽车参数
        self.num_ev = 50               # 电动汽车数量
        self.ev_battery_capacity = 60  # 单车电池容量 kWh
        self.ev_charge_power_max = 7   # 单车最大充电功率 kW
        self.ev_discharge_power_max = 7  # 单车最大放电功率 kW
        self.ev_soc_min = 0.2          # 最小SOC
        self.ev_soc_max = 0.95         # 最大SOC
        self.ev_charge_eff = 0.92      # 充电效率
        self.ev_discharge_eff = 0.92   # 放电效率
        
        # EV充放电成本（元/kWh）
        self.ev_charge_cost = 0.05     # 充电成本
        self.ev_discharge_revenue = 0.08  # 放电收益
        
        # 购电价格（分时电价，元/kWh）
        self.price_peak = 1.2          # 峰时电价 (8-11, 18-23)
        self.price_flat = 0.8          # 平时电价 (7-8, 11-18)
        self.price_valley = 0.4        # 谷时电价 (23-7)
        
        # 网损成本系数（元/kWh）
        self.loss_cost = 0.6
        
        # 负荷参数
        self.base_load = 5000          # 基础负荷 kW
        
        # IPRGO算法参数
        self.prgo_pop_size = 50        # 种群规模
        self.prgo_max_iter = 100       # 最大迭代次数
        self.prgo_dim = 10             # 优化维度（根据实际问题调整）
        
        # 滑动窗口参数
        self.sliding_window_size = 4   # 滑动窗口大小（4个15分钟 = 1小时）
        
    def get_electricity_price(self, hour):
        """
        获取分时电价
        
        参数:
            hour: 小时数 (0-23)
        
        返回:
            price: 电价 (元/kWh)
        """
        if 8 <= hour < 11 or 18 <= hour < 23:
            return self.price_peak
        elif 7 <= hour < 8 or 11 <= hour < 18:
            return self.price_flat
        else:
            return self.price_valley
    
    def get_electricity_price_array(self):
        """
        获取24小时电价数组
        
        返回:
            prices: 24小时电价数组
        """
        prices = np.zeros(24)
        for h in range(24):
            prices[h] = self.get_electricity_price(h)
        return prices


class NetworkData:
    """配电网络数据（IEEE 33节点系统）"""
    
    def __init__(self):
        # 支路数据：[起始节点, 终止节点, 电阻(Ω), 电抗(Ω)]
        self.branch_data = np.array([
            [1, 2, 0.0922, 0.0477],
            [2, 3, 0.4930, 0.2511],
            [3, 4, 0.3660, 0.1864],
            [4, 5, 0.3811, 0.1941],
            [5, 6, 0.8190, 0.7070],
            [6, 7, 0.1872, 0.6188],
            [7, 8, 1.7114, 1.2351],
            [8, 9, 1.0300, 0.7400],
            [9, 10, 1.0400, 0.7400],
            [10, 11, 0.1966, 0.0650],
            [11, 12, 0.3744, 0.1238],
            [12, 13, 1.4680, 1.1550],
            [13, 14, 0.5416, 0.7129],
            [14, 15, 0.5910, 0.5260],
            [15, 16, 0.7463, 0.5450],
            [16, 17, 1.2890, 1.7210],
            [17, 18, 0.7320, 0.5740],
            [2, 19, 0.1640, 0.1565],
            [19, 20, 1.5042, 1.3554],
            [20, 21, 0.4095, 0.4784],
            [21, 22, 0.7089, 0.9373],
            [3, 23, 0.4512, 0.3083],
            [23, 24, 0.8980, 0.7091],
            [24, 25, 0.8960, 0.7011],
            [6, 26, 0.2030, 0.1034],
            [26, 27, 0.2842, 0.1447],
            [27, 28, 1.0590, 0.9337],
            [28, 29, 0.8042, 0.7006],
            [29, 30, 0.5075, 0.2585],
            [30, 31, 0.9744, 0.9630],
            [31, 32, 0.3105, 0.3619],
            [32, 33, 0.3410, 0.5302]
        ])
        
        # 节点负荷数据（基准值，kW和kVar）
        self.node_load_base = np.array([
            [0, 0],      # 节点1（根节点）
            [100, 60],   # 节点2
            [90, 40],
            [120, 80],
            [60, 30],
            [60, 20],
            [200, 100],
            [200, 100],
            [60, 20],
            [60, 20],
            [45, 30],
            [60, 35],
            [60, 35],
            [120, 80],
            [60, 10],
            [60, 20],
            [60, 20],
            [90, 40],
            [90, 40],
            [90, 40],
            [90, 40],
            [90, 40],
            [90, 50],
            [420, 200],
            [420, 200],
            [60, 25],
            [60, 25],
            [60, 20],
            [120, 70],
            [200, 600],
            [150, 70],
            [210, 100],
            [60, 40]
        ])
        
        # 风电接入节点
        self.wind_buses = [6, 14]
        
        # 光伏接入节点
        self.pv_buses = [11, 24]
        
        # 储能接入节点
        self.ess_buses = [18, 30]
        
        # EV充电站接入节点
        self.ev_station_buses = [8, 20, 28]
