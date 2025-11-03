# -*- coding: utf-8 -*-
"""
数据生成模块：生成风光负荷预测数据
"""

import numpy as np
import matplotlib.pyplot as plt


class DataGenerator:
    """数据生成器"""
    
    def __init__(self, config):
        """
        初始化
        
        参数:
            config: SystemConfig对象
        """
        self.config = config
        np.random.seed(42)
    
    def generate_wind_power(self, periods, timestep):
        """
        生成风电功率预测数据
        
        参数:
            periods: 时段数
            timestep: 时间步长（小时）
        
        返回:
            wind_power: 风电功率数组 [num_wind, periods]
        """
        wind_power = np.zeros((self.config.num_wind, periods))
        
        for i in range(self.config.num_wind):
            capacity = self.config.wind_capacity[i]
            
            for t in range(periods):
                hour = (t * timestep) % 24
                
                # 风电出力模式：夜间和凌晨较大
                if 0 <= hour < 6:
                    base_cf = 0.6
                elif 6 <= hour < 12:
                    base_cf = 0.4
                elif 12 <= hour < 18:
                    base_cf = 0.3
                else:
                    base_cf = 0.5
                
                # 添加随机波动
                noise = np.random.normal(0, 0.05)
                cf = np.clip(base_cf + noise, 0, 0.9)
                
                wind_power[i, t] = capacity * cf
        
        return wind_power
    
    def generate_pv_power(self, periods, timestep):
        """
        生成光伏功率预测数据
        
        参数:
            periods: 时段数
            timestep: 时间步长（小时）
        
        返回:
            pv_power: 光伏功率数组 [num_pv, periods]
        """
        pv_power = np.zeros((self.config.num_pv, periods))
        
        for i in range(self.config.num_pv):
            capacity = self.config.pv_capacity[i]
            
            for t in range(periods):
                hour = (t * timestep) % 24
                
                # 光伏出力模式：白天有出力
                if 6 <= hour < 18:
                    # 使用正弦函数模拟光伏出力曲线
                    hour_angle = (hour - 6) / 12 * np.pi
                    base_cf = 0.8 * np.sin(hour_angle)
                else:
                    base_cf = 0
                
                # 添加随机波动
                if base_cf > 0:
                    noise = np.random.normal(0, 0.03)
                    cf = np.clip(base_cf + noise, 0, 0.85)
                else:
                    cf = 0
                
                pv_power[i, t] = capacity * cf
        
        return pv_power
    
    def generate_load_profile(self, periods, timestep):
        """
        生成负荷曲线
        
        参数:
            periods: 时段数
            timestep: 时间步长（小时）
        
        返回:
            load: 负荷数组 [periods]
        """
        load = np.zeros(periods)
        base_load = self.config.base_load
        
        for t in range(periods):
            hour = (t * timestep) % 24
            
            # 负荷曲线模式
            if 0 <= hour < 6:
                load_factor = 0.5
            elif 6 <= hour < 8:
                load_factor = 0.7
            elif 8 <= hour < 12:
                load_factor = 0.9
            elif 12 <= hour < 14:
                load_factor = 0.85
            elif 14 <= hour < 18:
                load_factor = 0.95
            elif 18 <= hour < 22:
                load_factor = 1.0
            else:
                load_factor = 0.7
            
            # 添加随机波动
            noise = np.random.normal(0, 0.02)
            factor = np.clip(load_factor + noise, 0.3, 1.1)
            
            load[t] = base_load * factor
        
        return load
    
    def generate_ev_arrival_departure(self):
        """
        生成电动汽车到达和离开时间
        
        返回:
            ev_schedule: EV调度信息字典
                - arrival_time: 到达时间（小时）
                - departure_time: 离开时间（小时）
                - arrival_soc: 到达时SOC
                - required_soc: 离开时需求SOC
        """
        ev_schedule = {
            'arrival_time': np.zeros(self.config.num_ev),
            'departure_time': np.zeros(self.config.num_ev),
            'arrival_soc': np.zeros(self.config.num_ev),
            'required_soc': np.zeros(self.config.num_ev)
        }
        
        for i in range(self.config.num_ev):
            # 到达时间：主要在18-22点
            arrival_hour = np.random.normal(20, 2)
            arrival_hour = np.clip(arrival_hour, 18, 23)
            ev_schedule['arrival_time'][i] = arrival_hour
            
            # 离开时间：主要在7-9点
            departure_hour = np.random.normal(8, 1)
            departure_hour = np.clip(departure_hour, 6, 10)
            ev_schedule['departure_time'][i] = departure_hour
            
            # 到达时SOC：0.2-0.5
            arrival_soc = np.random.uniform(0.2, 0.5)
            ev_schedule['arrival_soc'][i] = arrival_soc
            
            # 需求SOC：0.8-0.95
            required_soc = np.random.uniform(0.8, 0.95)
            ev_schedule['required_soc'][i] = required_soc
        
        return ev_schedule
    
    def generate_forecast_error(self, actual_data, error_std):
        """
        生成预测误差
        
        参数:
            actual_data: 实际数据
            error_std: 误差标准差
        
        返回:
            forecast_data: 预测数据
        """
        error = np.random.normal(0, error_std, actual_data.shape)
        forecast_data = actual_data + error
        forecast_data = np.maximum(forecast_data, 0)
        
        return forecast_data
    
    def generate_all_scenarios(self):
        """
        生成三个场景的数据
        
        返回:
            scenarios: 场景数据字典
        """
        scenarios = {}
        
        # 场景1：晴天，高光伏出力
        scenarios['scenario1'] = {
            'name': '场景1：晴天高光伏',
            'wind_power_24h': self.generate_wind_power(24, 1.0) * 0.8,
            'pv_power_24h': self.generate_pv_power(24, 1.0) * 1.2,
            'load_24h': self.generate_load_profile(24, 1.0) * 1.0,
            'wind_power_48h': self.generate_wind_power(48, 0.5) * 0.8,
            'pv_power_48h': self.generate_pv_power(48, 0.5) * 1.2,
            'load_48h': self.generate_load_profile(48, 0.5) * 1.0,
            'wind_power_96h': self.generate_wind_power(96, 0.25) * 0.8,
            'pv_power_96h': self.generate_pv_power(96, 0.25) * 1.2,
            'load_96h': self.generate_load_profile(96, 0.25) * 1.0
        }
        
        # 场景2：多云，中等出力
        scenarios['scenario2'] = {
            'name': '场景2：多云中等出力',
            'wind_power_24h': self.generate_wind_power(24, 1.0) * 1.0,
            'pv_power_24h': self.generate_pv_power(24, 1.0) * 0.7,
            'load_24h': self.generate_load_profile(24, 1.0) * 1.1,
            'wind_power_48h': self.generate_wind_power(48, 0.5) * 1.0,
            'pv_power_48h': self.generate_pv_power(48, 0.5) * 0.7,
            'load_48h': self.generate_load_profile(48, 0.5) * 1.1,
            'wind_power_96h': self.generate_wind_power(96, 0.25) * 1.0,
            'pv_power_96h': self.generate_pv_power(96, 0.25) * 0.7,
            'load_96h': self.generate_load_profile(96, 0.25) * 1.1
        }
        
        # 场景3：阴天大风，高风电出力
        scenarios['scenario3'] = {
            'name': '场景3：阴天大风高风电',
            'wind_power_24h': self.generate_wind_power(24, 1.0) * 1.3,
            'pv_power_24h': self.generate_pv_power(24, 1.0) * 0.4,
            'load_24h': self.generate_load_profile(24, 1.0) * 0.95,
            'wind_power_48h': self.generate_wind_power(48, 0.5) * 1.3,
            'pv_power_48h': self.generate_pv_power(48, 0.5) * 0.4,
            'load_48h': self.generate_load_profile(48, 0.5) * 0.95,
            'wind_power_96h': self.generate_wind_power(96, 0.25) * 1.3,
            'pv_power_96h': self.generate_pv_power(96, 0.25) * 0.4,
            'load_96h': self.generate_load_profile(96, 0.25) * 0.95
        }
        
        # 为每个场景生成EV调度
        for scenario_key in scenarios:
            scenarios[scenario_key]['ev_schedule'] = self.generate_ev_arrival_departure()
        
        return scenarios
    
    def plot_scenario_data(self, scenario_data, scenario_name):
        """
        绘制场景数据
        
        参数:
            scenario_data: 场景数据
            scenario_name: 场景名称
        """
        fig, axes = plt.subplots(3, 1, figsize=(12, 10))
        
        # 绘制24小时数据
        time_24h = np.arange(24)
        axes[0].plot(time_24h, scenario_data['load_24h'], 'b-', linewidth=2, label='负荷')
        axes[0].plot(time_24h, np.sum(scenario_data['wind_power_24h'], axis=0), 'g--', linewidth=2, label='风电')
        axes[0].plot(time_24h, np.sum(scenario_data['pv_power_24h'], axis=0), 'r--', linewidth=2, label='光伏')
        axes[0].set_xlabel('时间 (小时)')
        axes[0].set_ylabel('功率 (kW)')
        axes[0].set_title(f'{scenario_name} - 日前24小时数据')
        axes[0].legend()
        axes[0].grid(True)
        
        # 绘制48个半小时数据
        time_48h = np.arange(48) * 0.5
        axes[1].plot(time_48h, scenario_data['load_48h'], 'b-', linewidth=2, label='负荷')
        axes[1].plot(time_48h, np.sum(scenario_data['wind_power_48h'], axis=0), 'g--', linewidth=2, label='风电')
        axes[1].plot(time_48h, np.sum(scenario_data['pv_power_48h'], axis=0), 'r--', linewidth=2, label='光伏')
        axes[1].set_xlabel('时间 (小时)')
        axes[1].set_ylabel('功率 (kW)')
        axes[1].set_title(f'{scenario_name} - 日内48个半小时数据')
        axes[1].legend()
        axes[1].grid(True)
        
        # 绘制96个15分钟数据
        time_96h = np.arange(96) * 0.25
        axes[2].plot(time_96h, scenario_data['load_96h'], 'b-', linewidth=2, label='负荷')
        axes[2].plot(time_96h, np.sum(scenario_data['wind_power_96h'], axis=0), 'g--', linewidth=2, label='风电')
        axes[2].plot(time_96h, np.sum(scenario_data['pv_power_96h'], axis=0), 'r--', linewidth=2, label='光伏')
        axes[2].set_xlabel('时间 (小时)')
        axes[2].set_ylabel('功率 (kW)')
        axes[2].set_title(f'{scenario_name} - 实时96个15分钟数据')
        axes[2].legend()
        axes[2].grid(True)
        
        plt.tight_layout()
        return fig
