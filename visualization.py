import numpy as np
import tkinter as tk
from tkinter import ttk
import math

class MPCVisualizer:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("MPC 车辆控制可视化")
        self.root.geometry("1300x850")
        self.root.configure(bg="#f8f9fa")
        
        # 设置窗口图标（使用默认图标）
        try:
            self.root.iconbitmap(default="@icon.ico")
        except:
            pass  # 忽略图标设置错误
        
        # 创建主框架
        self.main_frame = ttk.Frame(self.root, padding="20")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建标题标签
        title_label = ttk.Label(self.main_frame, text="MPC 车辆速度控制演示", 
                              font=("Arial", 16, "bold"), foreground="#343a40")
        title_label.pack(pady=(0, 10))
        
        # 创建笔记本（标签页）
        style = ttk.Style()
        style.configure("TNotebook", background="#f8f9fa")
        style.configure("TNotebook.Tab", background="#e9ecef", 
                      foreground="#495057", font=("Arial", 10, "bold"))
        style.map("TNotebook.Tab", background=[("selected", "#dee2e6")])
        
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=10)
        
    def create_plot_frame(self, title):
        """创建一个新的图表框架"""
        frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(frame, text=title)
        return frame
    
    def plot_curve(self, frame, x, y_list, labels, title, x_label, y_label, colors=None, description=""):
        """绘制曲线图表"""
        # 创建画布
        canvas_width = 1000
        canvas_height = 480  # 增加高度以容纳描述和图例
        canvas = tk.Canvas(frame, width=canvas_width, height=canvas_height, bg="white")
        canvas.pack(fill=tk.BOTH, expand=True)
        
        # 绘制标题
        canvas.create_text(canvas_width//2, 20, text=title, font=("Arial", 14, "bold"), fill="#343a40")
        
        # 绘制描述
        if description:
            canvas.create_text(canvas_width//2, 45, text=description, font=("Arial", 10), fill="#6c757d", width=900)
        
        # 计算数据范围
        all_y = []
        for y in y_list:
            all_y.extend(y)
        
        if not all_y:
            return
        
        min_x, max_x = min(x), max(x)
        min_y, max_y = min(all_y), max(all_y)
        
        # 添加边距
        x_range = max_x - min_x if max_x != min_x else 1
        y_range = max_y - min_y if max_y != min_y else 1
        
        min_x -= x_range * 0.05
        max_x += x_range * 0.05
        min_y -= y_range * 0.05
        max_y += y_range * 0.05
        
        # 计算坐标映射
        padding = 60
        plot_width = canvas_width - 2 * padding
        plot_height = canvas_height - 2 * padding
        
        def x_to_pixel(val):
            return padding + (val - min_x) / (max_x - min_x) * plot_width
        
        def y_to_pixel(val):
            return canvas_height - padding - (val - min_y) / (max_y - min_y) * plot_height
        
        # 绘制背景网格
        num_x_grid = 10
        for i in range(num_x_grid + 1):
            grid_x = min_x + i * (max_x - min_x) / num_x_grid
            pixel_x = x_to_pixel(grid_x)
            canvas.create_line(pixel_x, padding, pixel_x, canvas_height - padding, 
                             fill="#e9ecef", dash=(2, 2))
        
        num_y_grid = 5
        for i in range(num_y_grid + 1):
            grid_y = min_y + i * (max_y - min_y) / num_y_grid
            pixel_y = y_to_pixel(grid_y)
            canvas.create_line(padding, pixel_y, canvas_width - padding, pixel_y, 
                             fill="#e9ecef", dash=(2, 2))
        
        # 绘制坐标轴
        canvas.create_line(padding, padding, padding, canvas_height - padding, width=2, fill="#495057")
        canvas.create_line(padding, canvas_height - padding, canvas_width - padding, canvas_height - padding, width=2, fill="#495057")
        
        # 绘制坐标轴标签
        canvas.create_text(padding - 20, canvas_height//2, text=y_label, angle=90, 
                         anchor=tk.CENTER, font=("Arial", 10, "bold"), fill="#495057")
        canvas.create_text(canvas_width//2, canvas_height - padding + 30, text=x_label, 
                         anchor=tk.CENTER, font=("Arial", 10, "bold"), fill="#495057")
        
        # 绘制刻度
        num_x_ticks = min(10, len(x))
        for i in range(num_x_ticks):
            tick_x = min_x + i * (max_x - min_x) / (num_x_ticks - 1)
            pixel_x = x_to_pixel(tick_x)
            canvas.create_line(pixel_x, canvas_height - padding, pixel_x, canvas_height - padding + 5, 
                             width=1, fill="#495057")
            canvas.create_text(pixel_x, canvas_height - padding + 20, text=f"{tick_x:.0f}", 
                             anchor=tk.CENTER, font=("Arial", 8), fill="#495057")
        
        num_y_ticks = 5
        for i in range(num_y_ticks):
            tick_y = min_y + i * (max_y - min_y) / (num_y_ticks - 1)
            pixel_y = y_to_pixel(tick_y)
            canvas.create_line(padding - 5, pixel_y, padding, pixel_y, 
                             width=1, fill="#495057")
            canvas.create_text(padding - 15, pixel_y, text=f"{tick_y:.1f}", 
                             anchor=tk.E, font=("Arial", 8), fill="#495057")
        
        # 预定义颜色（更美观的配色方案）
        default_colors = ["#E63946", "#1D3557", "#457B9D", "#A8DADC", "#F1FAEE"]
        if colors is None:
            colors = default_colors[:len(y_list)]
        
        # 绘制曲线
        for i, (y, label, color) in enumerate(zip(y_list, labels, colors)):
            if len(x) != len(y):
                continue
            
            # 绘制曲线
            points = []
            for xi, yi in zip(x, y):
                points.extend([x_to_pixel(xi), y_to_pixel(yi)])
            
            if len(points) >= 4:
                canvas.create_line(points, fill=color, width=2.5, tags=f"line{i}", 
                                 smooth=True, splinesteps=3)
            
            # 绘制图例
            legend_x = padding + 20
            legend_y = padding + 10 + i * 25
            canvas.create_rectangle(legend_x, legend_y, legend_x + 15, legend_y + 10, fill=color)
            canvas.create_text(legend_x + 25, legend_y + 5, text=label, anchor=tk.W, 
                             font=("Arial", 9), fill="#495057")
    
    def plot_state_tracking(self, t, v, v_ref, title="速度跟踪曲线"):
        """
        绘制速度跟踪曲线
        
        参数：
        t: 时间步
        v: 实际速度序列 [m/s]
        v_ref: 参考速度序列 [m/s]
        title: 图表标题
        """
        description = "此图表显示车辆实际速度与目标速度的跟踪情况。红色曲线表示实际速度，蓝色曲线表示目标速度。"
        frame = self.create_plot_frame(title)
        self.plot_curve(frame, t, [v, v_ref], ["实际速度", "目标速度"], 
                       title, "时间步", "速度 (m/s)", ["#FF0000", "#0000FF"], description)
    
    def plot_control_output(self, t, a, title="加速度输出曲线"):
        """
        绘制加速度输出曲线
        
        参数：
        t: 时间步
        a: 加速度序列 [m/s²]
        title: 图表标题
        """
        description = "此图表显示MPC控制器输出的加速度变化。绿色曲线表示加速度值，反映了控制器为跟踪目标速度而做出的调整。"
        frame = self.create_plot_frame(title)
        self.plot_curve(frame, t, [a], ["加速度"], 
                       title, "时间步", "加速度 (m/s²)", ["#00FF00"], description)
    
    def plot_parameter_comparison(self, t, v_list, a_list, labels, title="参数对比曲线"):
        """
        绘制不同参数下的对比曲线
        
        参数：
        t: 时间步
        v_list: 不同参数下的速度序列列表
        a_list: 不同参数下的加速度序列列表
        labels: 参数标签列表
        title: 图表标题
        """
        # 创建综合对比图表
        frame = self.create_plot_frame(title)
        
        # 创建画布
        canvas_width = 1000
        canvas_height = 650  # 增加高度以容纳两个子图和详细说明
        canvas = tk.Canvas(frame, width=canvas_width, height=canvas_height, bg="white")
        canvas.pack(fill=tk.BOTH, expand=True)
        
        # 绘制标题
        canvas.create_text(canvas_width//2, 25, text=title, font=("Arial", 14, "bold"), fill="#343a40")
        
        # 绘制详细描述
        if title == "预测时域对比":
            description = "预测时域是MPC的核心参数之一，决定了控制器预测未来的步数。\n" \
                         "- 预测时域越长，控制精度越高，但计算量也越大\n" \
                         "- 短期预测(N=5)：响应速度快，但可能不够精确\n" \
                         "- 长期预测(N=10)：精度更高，但计算成本增加"
        elif title == "控制平滑度对比":
            description = "控制权重(lambda)用于平衡速度跟踪精度和加速度平滑度。\n" \
                         "- lambda=0.1：更注重速度跟踪，加速度变化较大，响应速度快\n" \
                         "- lambda=1.0：更注重加速度平滑，乘坐更舒适，但响应较慢"
        elif title == "加速度约束对比":
            description = "加速度约束限制了车辆的最大加速能力，确保控制指令的物理可行性。\n" \
                         "- a_max=2.0：更符合实际车辆性能，加速较为平缓\n" \
                         "- a_max=5.0：加速更快，但可能超出实际车辆能力范围"
        else:
            description = f"此图表显示不同{title}下的控制效果对比。速度图表显示速度响应，加速度图表显示控制输入。"
        
        canvas.create_text(canvas_width//2, 70, text=description, font=("Arial", 10), fill="#6c757d", width=900, justify=tk.LEFT)
        
        # 计算速度数据范围
        all_v = []
        for v in v_list:
            all_v.extend(v)
        min_v, max_v = min(all_v), max(all_v)
        v_range = max_v - min_v if max_v != min_v else 1
        min_v -= v_range * 0.05
        max_v += v_range * 0.05
        
        # 计算加速度数据范围
        all_a = []
        for a in a_list:
            all_a.extend(a)
        min_a, max_a = min(all_a), max(all_a)
        a_range = max_a - min_a if max_a != min_a else 1
        min_a -= a_range * 0.05
        max_a += a_range * 0.05
        
        # 计算坐标映射
        padding = 70
        text_height = 120  # 为文字说明留出空间
        plot_width = canvas_width - 2 * padding
        plot_height = (canvas_height - text_height - 3 * padding) // 2
        
        def x_to_pixel(val):
            return padding + (val - min(t)) / (max(t) - min(t)) * plot_width
        
        def v_to_pixel(val, offset=0):
            return text_height + padding + offset + plot_height - (val - min_v) / (max_v - min_v) * plot_height
        
        def a_to_pixel(val, offset=0):
            return text_height + padding + offset + plot_height - (val - min_a) / (max_a - min_a) * plot_height
        
        # 绘制速度图表
        # 背景网格
        num_x_grid = 10
        for i in range(num_x_grid + 1):
            grid_x = min(t) + i * (max(t) - min(t)) / num_x_grid
            pixel_x = x_to_pixel(grid_x)
            canvas.create_line(pixel_x, text_height + padding, pixel_x, text_height + padding + plot_height, 
                             fill="#e9ecef", dash=(2, 2))
        
        num_y_grid = 5
        for i in range(num_y_grid + 1):
            grid_v = min_v + i * (max_v - min_v) / num_y_grid
            pixel_v = v_to_pixel(grid_v)
            canvas.create_line(padding, pixel_v, canvas_width - padding, pixel_v, 
                             fill="#e9ecef", dash=(2, 2))
        
        # 坐标轴
        canvas.create_line(padding, text_height + padding, padding, text_height + padding + plot_height, width=2, fill="#495057")
        canvas.create_line(padding, text_height + padding + plot_height, canvas_width - padding, text_height + padding + plot_height, width=2, fill="#495057")
        
        # 坐标轴标签
        canvas.create_text(padding - 20, text_height + padding + plot_height//2, text="速度 (m/s)", angle=90, 
                         anchor=tk.CENTER, font=("Arial", 10, "bold"), fill="#495057")
        canvas.create_text(canvas_width//2, text_height + padding + plot_height + 15, text="时间步", 
                         anchor=tk.CENTER, font=("Arial", 10, "bold"), fill="#495057")
        
        # 标题
        canvas.create_text(canvas_width//2, text_height + padding - 10, text="速度响应对比", 
                         font=("Arial", 12, "bold"), fill="#495057")
        
        # 绘制速度曲线
        default_colors = ["#E63946", "#1D3557", "#457B9D", "#A8DADC", "#F1FAEE"]
        colors = default_colors[:len(v_list)]
        
        for i, (v, label, color) in enumerate(zip(v_list, labels, colors)):
            points = []
            for xi, yi in zip(t, v):
                points.extend([x_to_pixel(xi), v_to_pixel(yi)])
            
            if len(points) >= 4:
                canvas.create_line(points, fill=color, width=2.5, smooth=False)
        
        # 绘制加速度图表
        offset = plot_height + padding
        
        # 背景网格
        for i in range(num_x_grid + 1):
            grid_x = min(t) + i * (max(t) - min(t)) / num_x_grid
            pixel_x = x_to_pixel(grid_x)
            canvas.create_line(pixel_x, text_height + offset + padding, pixel_x, text_height + offset + padding + plot_height, 
                             fill="#e9ecef", dash=(2, 2))
        
        for i in range(num_y_grid + 1):
            grid_a = min_a + i * (max_a - min_a) / num_y_grid
            pixel_a = a_to_pixel(grid_a, offset)
            canvas.create_line(padding, pixel_a, canvas_width - padding, pixel_a, 
                             fill="#e9ecef", dash=(2, 2))
        
        # 坐标轴
        canvas.create_line(padding, text_height + offset + padding, padding, text_height + offset + padding + plot_height, width=2, fill="#495057")
        canvas.create_line(padding, text_height + offset + padding + plot_height, canvas_width - padding, text_height + offset + padding + plot_height, width=2, fill="#495057")
        
        # 坐标轴标签
        canvas.create_text(padding - 20, text_height + offset + padding + plot_height//2, text="加速度 (m/s²)", angle=90, 
                         anchor=tk.CENTER, font=("Arial", 10, "bold"), fill="#495057")
        canvas.create_text(canvas_width//2, text_height + offset + padding + plot_height + 15, text="时间步", 
                         anchor=tk.CENTER, font=("Arial", 10, "bold"), fill="#495057")
        
        # 标题
        canvas.create_text(canvas_width//2, text_height + offset + padding - 10, text="加速度输出对比", 
                         font=("Arial", 12, "bold"), fill="#495057")
        
        # 绘制加速度曲线
        for i, (a, label, color) in enumerate(zip(a_list, labels, colors)):
            points = []
            for xi, yi in zip(t, a):
                points.extend([x_to_pixel(xi), a_to_pixel(yi, offset)])
            
            if len(points) >= 4:
                canvas.create_line(points, fill=color, width=2.5, smooth=False)
        
        # 绘制图例
        legend_x = canvas_width - padding + 10
        legend_y = text_height - 40  # 调整图例位置，避免与文字说明重叠
        for i, (label, color) in enumerate(zip(labels, colors)):
            canvas.create_rectangle(legend_x, legend_y, legend_x + 15, legend_y + 10, fill=color)
            canvas.create_text(legend_x + 25, legend_y + 5, text=label, anchor=tk.W, 
                             font=("Arial", 9), fill="#495057")
            legend_y += 25
    
    def plot_prediction_horizon(self, v_pred, a_opt, title="MPC预测时域示例"):
        """
        绘制预测时域内的速度和加速度序列
        
        参数：
        v_pred: 预测的速度序列
        a_opt: 最优加速度序列
        title: 图表标题
        """
        # 提取数据
        t = list(range(len(v_pred)))
        v = [v_pred[i][0] for i in range(len(v_pred))]
        a = list(a_opt) + [None] * (len(v_pred) - len(a_opt))  # 填充None值
        
        # 过滤掉None值
        valid_t = []
        valid_a = []
        for i, ai in enumerate(a):
            if ai is not None:
                valid_t.append(t[i])
                valid_a.append(ai)
        
        frame = self.create_plot_frame(title)
        
        # 创建双Y轴图表
        canvas_width = 1000
        canvas_height = 650  # 增加高度以容纳详细描述
        canvas = tk.Canvas(frame, width=canvas_width, height=canvas_height, bg="white")
        canvas.pack(fill=tk.BOTH, expand=True)
        
        # 绘制标题
        canvas.create_text(canvas_width//2, 25, text=title, font=("Arial", 14, "bold"), fill="#343a40")
        
        # 绘制详细描述
        description = "MPC预测时域示例展示了控制器如何预测未来速度并规划加速度序列。\n"
        description += "- 红色曲线：预测的未来速度轨迹\n"
        description += "- 蓝色曲线：规划的最优加速度序列\n"
        description += "- 预测步：控制器预测未来的时间步数\n"
        description += "- 核心原理：在预测时域内寻找最优控制序列，仅执行第一个控制量\n"
        description += "- 滚动优化：每步更新状态后重新预测，确保控制的实时性"
        canvas.create_text(canvas_width//2, 80, text=description, font=("Arial", 10), fill="#6c757d", width=900, justify=tk.LEFT)
        
        # 计算速度数据范围
        min_v, max_v = min(v), max(v)
        v_range = max_v - min_v if max_v != min_v else 1
        min_v -= v_range * 0.05
        max_v += v_range * 0.05
        
        # 计算加速度数据范围
        min_a, max_a = min(valid_a), max(valid_a)
        a_range = max_a - min_a if max_a != min_a else 1
        min_a -= a_range * 0.05
        max_a += a_range * 0.05
        
        # 计算坐标映射
        left_padding = 90  # 增加左边距
        right_padding = 100  # 增加右边距
        text_height = 140  # 为文字说明留出更多空间
        plot_width = canvas_width - left_padding - right_padding
        plot_height = canvas_height - text_height - 40
        
        def x_to_pixel(val):
            return left_padding + (val - min(t)) / (max(t) - min(t)) * plot_width
        
        def v_to_pixel(val):
            return text_height + 20 + plot_height - (val - min_v) / (max_v - min_v) * plot_height
        
        def a_to_pixel(val):
            return text_height + 20 + plot_height - (val - min_a) / (max_a - min_a) * plot_height
        
        # 绘制背景网格
        num_x_grid = 10
        for i in range(num_x_grid + 1):
            grid_x = min(t) + i * (max(t) - min(t)) / num_x_grid
            pixel_x = x_to_pixel(grid_x)
            canvas.create_line(pixel_x, text_height + 20, pixel_x, text_height + 20 + plot_height, 
                             fill="#e9ecef", dash=(2, 2))
        
        num_y_grid = 5
        for i in range(num_y_grid + 1):
            # 速度网格
            grid_v = min_v + i * (max_v - min_v) / num_y_grid
            pixel_v = v_to_pixel(grid_v)
            canvas.create_line(left_padding, pixel_v, canvas_width - right_padding, pixel_v, 
                             fill="#e9ecef", dash=(2, 2))
        
        # 绘制坐标轴
        canvas.create_line(left_padding, text_height + 20, left_padding, text_height + 20 + plot_height, width=2, fill="#495057")
        canvas.create_line(left_padding, text_height + 20 + plot_height, canvas_width - right_padding, text_height + 20 + plot_height, width=2, fill="#495057")
        
        # 绘制坐标轴标签
        canvas.create_text(left_padding - 30, text_height + 20 + plot_height//2, text="速度 (m/s)", angle=90, 
                         anchor=tk.CENTER, font=("Arial", 10, "bold"), fill="#495057")
        canvas.create_text(canvas_width - right_padding + 40, text_height + 20 + plot_height//2, text="加速度 (m/s²)", angle=270, 
                         anchor=tk.CENTER, font=("Arial", 10, "bold"), fill="#495057")
        canvas.create_text(canvas_width//2, text_height + 20 + plot_height + 30, text="预测步", 
                         anchor=tk.CENTER, font=("Arial", 10, "bold"), fill="#495057")
        
        # 绘制刻度
        num_ticks = min(10, len(t))
        for i in range(num_ticks):
            tick_t = min(t) + i * (max(t) - min(t)) / (num_ticks - 1)
            pixel_x = x_to_pixel(tick_t)
            canvas.create_line(pixel_x, text_height + 20 + plot_height, pixel_x, text_height + 20 + plot_height + 5, 
                             width=1, fill="#495057")
            canvas.create_text(pixel_x, text_height + 20 + plot_height + 20, text=f"{tick_t:.0f}", 
                             anchor=tk.CENTER, font=("Arial", 8), fill="#495057")
        
        # 绘制速度刻度
        num_v_ticks = 5
        for i in range(num_v_ticks):
            tick_v = min_v + i * (max_v - min_v) / (num_v_ticks - 1)
            pixel_v = v_to_pixel(tick_v)
            canvas.create_line(left_padding - 5, pixel_v, left_padding, pixel_v, 
                             width=1, fill="#495057")
            canvas.create_text(left_padding - 15, pixel_v, text=f"{tick_v:.1f}", 
                             anchor=tk.E, font=("Arial", 8), fill="#495057")
        
        # 绘制加速度刻度
        num_a_ticks = 5
        for i in range(num_a_ticks):
            tick_a = min_a + i * (max_a - min_a) / (num_a_ticks - 1)
            pixel_a = a_to_pixel(tick_a)
            canvas.create_line(canvas_width - right_padding, pixel_a, canvas_width - right_padding + 5, pixel_a, 
                             width=1, fill="#495057")
            canvas.create_text(canvas_width - right_padding + 30, pixel_a, text=f"{tick_a:.1f}", 
                             anchor=tk.W, font=("Arial", 8), fill="#495057")
        
        # 绘制速度曲线
        v_points = []
        for ti, vi in zip(t, v):
            v_points.extend([x_to_pixel(ti), v_to_pixel(vi)])
        
        if len(v_points) >= 4:
            canvas.create_line(v_points, fill="#E63946", width=2.5, smooth=False)
        
        # 绘制加速度曲线
        a_points = []
        for ti, ai in zip(valid_t, valid_a):
            a_points.extend([x_to_pixel(ti), a_to_pixel(ai)])
        
        if len(a_points) >= 4:
            canvas.create_line(a_points, fill="#1D3557", width=2.5, smooth=False)
        
        # 绘制图例
        legend_x = left_padding + 20
        legend_y = text_height - 50
        canvas.create_rectangle(legend_x, legend_y, legend_x + 15, legend_y + 10, fill="#E63946")
        canvas.create_text(legend_x + 25, legend_y + 5, text="预测速度", anchor=tk.W, 
                         font=("Arial", 9), fill="#495057")
        
        canvas.create_rectangle(legend_x, legend_y + 25, legend_x + 15, legend_y + 35, fill="#1D3557")
        canvas.create_text(legend_x + 25, legend_y + 30, text="加速度", anchor=tk.W, 
                         font=("Arial", 9), fill="#495057")
    
    def show(self):
        """显示可视化窗口"""
        self.root.mainloop()

# 保持向后兼容的函数
def plot_state_tracking(t, v, v_ref, title="速度跟踪曲线"):
    viz = MPCVisualizer()
    viz.plot_state_tracking(t, v, v_ref, title)
    viz.show()

def plot_control_output(t, a, title="加速度输出曲线"):
    viz = MPCVisualizer()
    viz.plot_control_output(t, a, title)
    viz.show()

def plot_parameter_comparison(t, v_list, a_list, labels, title="参数对比曲线"):
    viz = MPCVisualizer()
    viz.plot_parameter_comparison(t, v_list, a_list, labels, title)
    viz.show()

def plot_prediction_horizon(v_pred, a_opt, title="预测时域内的速度和加速度"):
    viz = MPCVisualizer()
    viz.plot_prediction_horizon(v_pred, a_opt, title)
    viz.show()