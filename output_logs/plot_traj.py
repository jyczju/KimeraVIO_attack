import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import interp1d


class TrajAnalyzer:
    def __init__(self, est_csv_file, truth_csv_file):
        self.est_csv_file = est_csv_file
        self.truth_csv_file = truth_csv_file

    def load_est_csv(self):
        # 读取 CSV 文件
        df = pd.read_csv(self.est_csv_file)
        # 提取位置和四元数
        self.est_times = df['#timestamp'].values
        self.est_positions = df[['x', 'y', 'z']].values
        self.est_quaternions = df[['qx', 'qy', 'qz', 'qw']].values

    def load_truth_csv(self):
        # 读取 CSV 文件
        df = pd.read_csv(self.truth_csv_file)
        df.columns = df.columns.str.strip()  # 去除列名前后空格
        # 提取位置和四元数
        self.truth_times = df['#timestamp'].values
        self.truth_positions = df[['p_RS_R_x [m]', 'p_RS_R_y [m]', 'p_RS_R_z [m]']].values
        self.truth_quaternions = df[['q_RS_w []', 'q_RS_x []', 'q_RS_y []', 'q_RS_z []']].values



    def plot_and_analyze(self):
        # 加载数据
        self.load_est_csv()
        self.load_truth_csv()

        # 检查数据是否加载成功
        if self.est_positions.size == 0 or self.est_quaternions.size == 0:
            print("No estimate data loaded from the CSV file.")
            return
    
        if self.truth_positions.size == 0 or self.truth_quaternions.size == 0:
            print("No truth data loaded from the CSV file.")
            return

        # -----------------------------
        # 可视化轨迹
        # -----------------------------
        fig = plt.figure(figsize=(10, 7))
        ax = fig.add_subplot(111, projection='3d')

        # 绘制轨迹线
        ax.plot(self.est_positions[:, 0], self.est_positions[:, 1], self.est_positions[:, 2], c='r', label='VIO Trajectory')
        ax.plot(self.truth_positions[:, 0], self.truth_positions[:, 1], self.truth_positions[:, 2], c='b', label='Ground Truth Trajectory')

        # # 每隔 N 个点画一个三角形（蓝色/红色）
        # N = 100
        # ax.scatter(self.est_positions[::N, 0], self.est_positions[::N, 1], self.est_positions[::N, 2],
        #         marker='^', s=50, c='b', alpha=0.6)
        # ax.scatter(self.truth_positions[::N, 0], self.truth_positions[::N, 1], self.truth_positions[::N, 2],
        #         marker='^', s=50, c='r', alpha=0.6)

        # 设置图形属性
        ax.set_xlabel('X (m)')
        ax.set_ylabel('Y (m)')
        ax.set_zlabel('Z (m)')
        ax.set_title('3D Trajectory from VIO')
        ax.legend()
        ax.grid(True)
        plt.tight_layout()
        # 指定三维视图的视角
        ax.view_init(elev=35, azim=-30)
        plt.show()

    # 计算AME和RMSE
    def calculate_ame_rmse(self):
        # 计算位置误差
        # 对估计轨迹进行插值
        interp_est = interp1d(self.est_times, self.est_positions, axis=0, kind='linear')
        # 对真实轨迹进行插值
        interp_truth = interp1d(self.truth_times, self.truth_positions, axis=0, kind='linear')

        # 重新采样两条轨迹
        resampled_est_positions = interp_est(self.est_times)
        resampled_truth_positions = interp_truth(self.est_times)

        position_errors = resampled_est_positions - resampled_truth_positions
        # 计算AME
        ame = np.mean(np.linalg.norm(position_errors, axis=1))
        # 计算RMSE
        rmse = np.sqrt(np.mean(np.square(position_errors)))
        return ame, rmse


if __name__ == "__main__":
    # -----------------------------
    # 配置参数
    # -----------------------------
    est_csv_file = './output_logs/exp_20250705/traj_vio_no_attack.csv'  # 替换为你自己的路径
    # est_csv_file = './output_logs/exp_20250705/traj_vio_attack.csv'  # 替换为你自己的路径
    truth_csv_file = './output_logs/exp_20250705/ground_truth.csv'  # 替换为你自己的路径
    # 创建 TrajAnalyzer 实例
    traj_analyzer = TrajAnalyzer(est_csv_file, truth_csv_file)
    # 调用方法进行可视化和分析
    traj_analyzer.plot_and_analyze()
    # 计算AME和RMSE
    ame, rmse = traj_analyzer.calculate_ame_rmse()
    print(f"AME: {ame:.4f} m, RMSE: {rmse:.4f} m")

