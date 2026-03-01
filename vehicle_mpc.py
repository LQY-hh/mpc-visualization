import numpy as np

class VehicleMPC:
    """
    车辆MPC控制器类
    实现基于模型预测控制的车辆速度控制
    """
    
    def __init__(self, N=10, lambda_=0.1, a_max=2.0):
        """
        初始化车辆MPC控制器
        
        参数：
        N: 预测时域长度（时间步数）
        lambda_: 控制量权重，用于平衡速度跟踪和加速度平滑度
        a_max: 加速度最大值（绝对值）
        """
        # 系统参数（车辆动力学模型）
        self.A = np.array([[0.95]])  # 状态转移矩阵：速度衰减因子
        self.B = np.array([[0.1]])   # 控制输入矩阵：加速度对速度的影响
        
        # MPC参数
        self.N = N              # 预测时域长度
        self.lambda_ = lambda_  # 控制量权重
        self.a_max = a_max      # 加速度限制
    
    def predict_speed(self, v0, a_sequence):
        """
        预测模型：根据当前速度和加速度序列预测未来速度
        
        参数：
        v0: 当前车速 [m/s]
        a_sequence: 加速度序列 [a(0), a(1), ..., a(N-1)] [m/s²]
        
        返回：
        v_pred: 预测的速度序列 [v(0), v(1), ..., v(N)] [m/s]
        """
        N = len(a_sequence)
        v_pred = np.zeros((N + 1, 1))
        v_pred[0] = v0
        
        # 预测未来N步速度
        for k in range(N):
            v_pred[k+1] = self.A @ v_pred[k] + self.B @ np.array([[a_sequence[k]]])
        
        return v_pred
    
    def compute_cost(self, v_pred, a_sequence, v_ref):
        """
        计算代价函数
        
        参数：
        v_pred: 预测的速度序列
        a_sequence: 加速度序列
        v_ref: 参考速度序列
        
        返回：
        cost: 代价函数值
        """
        cost = 0.0
        
        # 速度跟踪误差代价（使用预测的未来速度）
        for k in range(1, len(v_pred)):
            error = v_ref[k-1] - v_pred[k][0]
            # 对不同时刻的误差赋予不同权重，增强预测时域的影响
            time_weight = 1.0 + k * 0.2  # 时间越远的误差权重越大
            cost += time_weight * error ** 2
        
        # 加速度平滑代价（增加权重的影响）
        for i, a in enumerate(a_sequence):
            # 对不同时刻的加速度赋予不同权重，增强控制效果的差异
            weight = 1.0 + i * 0.1  # 时间越远的控制量权重越小
            cost += self.lambda_ * weight * (a ** 2)
        
        return cost
    
    def gradient_descent(self, v0, v_ref, max_iter=1000, learning_rate=0.1, tol=1e-6):
        """
        梯度下降法求解最优加速度序列
        
        参数：
        v0: 当前车速
        v_ref: 参考速度序列
        max_iter: 最大迭代次数
        learning_rate: 学习率
        tol: 收敛阈值
        
        返回：
        a_opt: 最优加速度序列
        """
        # 初始化加速度序列为0
        a_opt = np.zeros(self.N)
        
        # 梯度下降迭代
        for i in range(max_iter):
            # 计算当前加速度序列下的预测速度
            v_pred = self.predict_speed(v0, a_opt)
            # 计算当前代价
            current_cost = self.compute_cost(v_pred, a_opt, v_ref)
            
            # 计算梯度
            gradient = np.zeros_like(a_opt)
            
            # 对每个加速度求偏导
            for k in range(self.N):
                # 扰动加速度
                delta_a = np.zeros_like(a_opt)
                delta_a[k] = 1e-6
                # 计算扰动后的预测速度
                v_pred_perturbed = self.predict_speed(v0, a_opt + delta_a)
                # 计算扰动后的代价
                cost_perturbed = self.compute_cost(v_pred_perturbed, a_opt + delta_a, v_ref)
                # 数值微分计算梯度
                gradient[k] = (cost_perturbed - current_cost) / 1e-6
            
            # 更新加速度序列
            a_opt_new = a_opt - learning_rate * gradient
            
            # 应用加速度约束
            a_opt_new = np.clip(a_opt_new, -self.a_max, self.a_max)
            
            # 计算新的代价
            v_pred_new = self.predict_speed(v0, a_opt_new)
            new_cost = self.compute_cost(v_pred_new, a_opt_new, v_ref)
            
            # 检查收敛
            if abs(new_cost - current_cost) < tol:
                break
            
            a_opt = a_opt_new
        
        return a_opt
    
    def solve(self, v0, v_ref):
        """
        求解MPC控制问题
        
        参数：
        v0: 当前车速
        v_ref: 参考速度序列
        
        返回：
        a0: 第一个加速度值（仅执行这个）
        v_pred: 预测的速度序列
        a_opt: 最优加速度序列
        """
        # 使用梯度下降法求解最优加速度序列
        a_opt = self.gradient_descent(v0, v_ref)
        
        # 预测速度序列
        v_pred = self.predict_speed(v0, a_opt)
        
        # 仅返回第一个加速度值
        a0 = a_opt[0]
        
        return a0, v_pred, a_opt