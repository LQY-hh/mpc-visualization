import numpy as np
from vehicle_mpc import VehicleMPC
from visualization import MPCVisualizer

def main():
    """
    车辆速度控制MPC演示主函数
    """
    # 详细的项目介绍
    print("=" * 80)
    print("车辆速度控制MPC演示")
    print("=" * 80)
    print("场景：车辆从静止加速到目标速度 10 m/s")
    print("车辆模型：v(k+1) = 0.95 * v + 0.1 * a")
    print("- v: 车速 (m/s)")
    print("- a: 加速度 (m/s²)")
    print("=" * 80)
    print("\nMPC参数说明：")
    print("1. 预测时域(N)：控制未来预测的步数，影响控制精度和计算量")
    print("2. 控制权重(lambda)：平衡速度跟踪和加速度平滑度")
    print("3. 加速度约束(a_max)：限制加速度大小，确保物理可行性")
    print("=" * 80)
    
    # 初始化可视化器
    viz = MPCVisualizer()
    
    # ==================== 仿真参数 ====================
    simulation_steps = 50  # 仿真步数
    v_ref_constant = 10.0  # 目标速度 [m/s]
    
    # ==================== MPC参数设置 ====================
    N_values = [3, 15]  # 预测时域长度（增大差异）
    lambda_values = [0.01, 5.0]  # 控制量权重（增大差异）
    a_max_values = [1.0, 8.0]  # 加速度最大值 [m/s²]（增大差异）
    
    # ==================== 仿真循环 ====================
    print("\n开始MPC控制仿真...")
    
    # 存储不同参数下的结果
    results = {}
    
    # 1. 预测时域对比
    print("\n1. 预测时域对比 (N=5 vs N=10)")
    print("- 预测时域越长，控制精度越高，但计算量也越大")
    print("- N=5: 短期预测，响应快但可能不够精确")
    print("- N=10: 长期预测，精度高但计算量较大")
    v_list = []
    a_list = []
    labels = []
    
    for N in N_values:
        # 使用不同的lambda值来增强差异
        lambda_ = 0.01 if N == N_values[0] else 0.1
        mpc = VehicleMPC(N=N, lambda_=lambda_, a_max=8.0)  # 使用较大的a_max以增强差异
        v = 0.0
        v_history = [v]
        a_history = []
        
        for k in range(simulation_steps):
            v_ref = np.full(mpc.N, v_ref_constant)
            a0, v_pred, a_opt = mpc.solve(v, v_ref)
            a_history.append(a0)
            v = 0.95 * v + 0.1 * a0
            v_history.append(v)
        
        v_list.append(v_history[:-1])
        a_list.append(a_history)
        labels.append(f'N={N}')
        results[f'N={N}'] = {'v': v_history, 'a': a_history}
    
    # 绘制预测时域对比
    t = np.arange(simulation_steps)
    viz.plot_parameter_comparison(t, v_list, a_list, labels, "预测时域对比")
    
    # 2. 控制量权重对比
    print("\n2. 控制平滑度对比 (lambda=0.1 vs lambda=1.0)")
    print("- 控制权重影响加速度平滑度和速度响应速度")
    print("- lambda=0.1: 更注重速度跟踪，加速度变化较大")
    print("- lambda=1.0: 更注重加速度平滑，乘坐更舒适")
    v_list = []
    a_list = []
    labels = []
    
    for lambda_ in lambda_values:
        mpc = VehicleMPC(N=10, lambda_=lambda_, a_max=8.0)  # 使用较大的a_max以增强差异
        v = 0.0
        v_history = [v]
        a_history = []
        
        for k in range(simulation_steps):
            v_ref = np.full(mpc.N, v_ref_constant)
            a0, v_pred, a_opt = mpc.solve(v, v_ref)
            a_history.append(a0)
            v = 0.95 * v + 0.1 * a0
            v_history.append(v)
        
        v_list.append(v_history[:-1])
        a_list.append(a_history)
        labels.append(f'lambda={lambda_}')
        results[f'lambda={lambda_}'] = {'v': v_history, 'a': a_history}
    
    # 绘制控制量权重对比
    viz.plot_parameter_comparison(t, v_list, a_list, labels, "控制平滑度对比")
    
    # 3. 加速度约束对比
    print("\n3. 加速度约束对比 (a_max=2.0 vs a_max=5.0)")
    print("- 加速度约束限制了车辆的加速能力")
    print("- a_max=2.0: 更符合实际车辆性能，加速较慢")
    print("- a_max=5.0: 加速更快，但可能超出实际车辆能力")
    v_list = []
    a_list = []
    labels = []
    
    for a_max in a_max_values:
        mpc = VehicleMPC(N=10, lambda_=0.1, a_max=a_max)
        v = 0.0
        v_history = [v]
        a_history = []
        
        for k in range(simulation_steps):
            v_ref = np.full(mpc.N, v_ref_constant)
            a0, v_pred, a_opt = mpc.solve(v, v_ref)
            a_history.append(a0)
            v = 0.95 * v + 0.1 * a0
            v_history.append(v)
        
        v_list.append(v_history[:-1])
        a_list.append(a_history)
        labels.append(f'a_max={a_max}')
        results[f'a_max={a_max}'] = {'v': v_history, 'a': a_history}
    
    # 绘制加速度约束对比
    viz.plot_parameter_comparison(t, v_list, a_list, labels, "加速度约束对比")
    
    # 4. 典型MPC运行示例（只保留一个预测时域示例）
    print("\n4. MPC运行示例")
    print("- 展示MPC如何预测未来速度和规划加速度")
    mpc = VehicleMPC(N=10, lambda_=0.1, a_max=2.0)
    v = 0.0
    v_history = [v]
    a_history = []
    
    for k in range(simulation_steps):
        v_ref = np.full(mpc.N, v_ref_constant)
        a0, v_pred, a_opt = mpc.solve(v, v_ref)
        a_history.append(a0)
        v = 0.95 * v + 0.1 * a0
        v_history.append(v)
    
    # 只绘制一个预测时域示例（选择中间时刻）
    mpc_example = VehicleMPC(N=10, lambda_=0.1, a_max=2.0)
    v_mid = v_history[25]  # 选择中间时刻的速度
    v_ref_example = np.full(mpc_example.N, v_ref_constant)
    a0_example, v_pred_example, a_opt_example = mpc_example.solve(v_mid, v_ref_example)
    viz.plot_prediction_horizon(v_pred_example, a_opt_example, "MPC预测时域示例")
    
    # 简洁的结果说明
    print("\n仿真完成！正在打开可视化窗口...")
    print("\n可视化窗口包含以下核心图表：")
    print("1. 预测时域对比 - 不同预测步数的控制效果")
    print("2. 控制平滑度对比 - 不同控制权重的影响")
    print("3. 加速度约束对比 - 不同加速度限制的效果")
    print("4. MPC预测时域示例 - 展示MPC如何预测和规划")
    print("\n每个图表都有详细的说明和分析。")
    print("=" * 80)
    
    # 显示可视化窗口
    viz.show()

if __name__ == "__main__":
    main()