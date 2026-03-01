import numpy as np

def create_reference_trajectory(t, type='step', amplitude=5.0):
    """
    创建参考轨迹
    
    参数：
    t: 时间步数组
    type: 轨迹类型 ('step', 'ramp', 'sin')
    amplitude: 轨迹幅度
    
    返回：
    x_ref: 参考轨迹数组
    """
    if type == 'step':
        # 阶跃参考
        x_ref = np.full_like(t, amplitude)
    elif type == 'ramp':
        # 斜坡参考
        x_ref = amplitude * t / max(t)
    elif type == 'sin':
        # 正弦参考
        x_ref = amplitude * np.sin(2 * np.pi * t / max(t))
    else:
        # 默认阶跃参考
        x_ref = np.full_like(t, amplitude)
    
    return x_ref

def compute_error_metrics(x, x_ref):
    """
    计算跟踪误差指标
    
    参数：
    x: 实际状态序列
    x_ref: 参考状态序列
    
    返回：
    metrics: 误差指标字典
    """
    # 计算跟踪误差
    error = x_ref - x
    
    # 均方根误差
    rmse = np.sqrt(np.mean(error**2))
    
    # 最大误差
    max_error = np.max(np.abs(error))
    
    # 平均绝对误差
    mae = np.mean(np.abs(error))
    
    metrics = {
        'rmse': rmse,
        'max_error': max_error,
        'mae': mae
    }
    
    return metrics

def print_error_metrics(metrics, label=""):
    """
    打印误差指标
    
    参数：
    metrics: 误差指标字典
    label: 指标标签
    """
    if label:
        print(f"\n{label} 误差指标：")
    else:
        print("\n误差指标：")
    
    print(f"- 均方根误差 (RMSE): {metrics['rmse']:.4f}")
    print(f"- 最大误差: {metrics['max_error']:.4f}")
    print(f"- 平均绝对误差 (MAE): {metrics['mae']:.4f}")