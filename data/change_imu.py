import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def signal_fill(signal, target_length):
    """
    将输入信号扩展到目标长度。
    如果当前长度小于目标长度，则循环重复信号直到达到目标长度。
    如果超过目标长度，则截断。
    """
    current_length = len(signal)
    if current_length >= target_length:
        return signal[:target_length]
    else:
        # 计算需要重复多少次，并拼接
        repeats = target_length // current_length + 1
        extended = np.tile(signal, repeats)
        return extended[:target_length]

def plot_signal(timestamps, angularv, angulara):
    tmptime = (timestamps - timestamps[0])/1e9

    # 绘制角速度和加速度
    plt.figure(figsize=(12, 6))
    plt.subplot(2, 1, 1)
    plt.plot(tmptime, angularv[:, 0], label='Angular Velocity X')
    plt.plot(tmptime, angularv[:, 1], label='Angular Velocity Y')
    plt.plot(tmptime, angularv[:, 2], label='Angular Velocity Z')
    plt.title('Angular Velocity')
    plt.xlabel('Timestamp [s]')
    plt.ylabel('Angular Velocity [rad/s]')
    plt.legend()
    plt.subplot(2, 1, 2)
    plt.plot(tmptime, angulara[:, 0], label='Acceleration X')
    plt.plot(tmptime, angulara[:, 1], label='Acceleration Y')
    plt.plot(tmptime, angulara[:, 2], label='Acceleration Z')
    plt.title('Acceleration')
    plt.xlabel('Timestamp [s]')
    plt.ylabel('Acceleration [m/s²]')
    plt.legend()
    plt.tight_layout()
    plt.show()



csv_file = './data/imu_no_attack.csv'  # 替换为你自己的路径
# 读取 CSV 文件
df = pd.read_csv(csv_file)
# 提取位置和四元数
timestamps = df['#timestamp [ns]'].values
angularv = df[['w_RS_S_x [rad s^-1]','w_RS_S_y [rad s^-1]','w_RS_S_z [rad s^-1]']].values
angulara = df[['a_RS_S_x [m s^-2]','a_RS_S_y [m s^-2]','a_RS_S_z [m s^-2]']].values
plot_signal(timestamps, angularv, angulara)




# 参数设置
# 根据时间戳计算采样频率
fs = round(1e9 / np.mean(np.diff(timestamps)))  # 采样频率 (Hz)
print("采样频率:", fs)
ts = 1 / fs                 # 采样间隔
T = 3                       # 攻击信号周期 (秒)
t = np.arange(0, T + ts, ts)  # 时间向量
fb = 20                      # 攻击频率 Hz
c = 1.0                       # 起始幅值
k = c / T                   # 下降斜率
target_length = timestamps.size       # 目标替换数组长度
print("目标长度:", target_length)

# 构造信号
A = c - k * t
gyo_att_unit = A * np.sin(2 * np.pi * fb * t)
acc_att_unit = (-k * np.sin(2 * np.pi * fb * t) +
                2 * fb * np.pi * np.cos(2 * np.pi * fb * t) * (c - k * t))
# acc_att_unit太大了，一般不超过9.8m/s²，所以需要缩放
if np.max(np.abs(acc_att_unit)) > 9.8:
    acc_att_unit = acc_att_unit / np.max(np.abs(acc_att_unit)) * 9.8

# 转置操作在 numpy 中不是必须的，因为是一维数组
# 但如果要保持与MATLAB一致的列向量形式，可以 reshape
gyo_att_unit = gyo_att_unit.reshape(-1, 1)
acc_att_unit = acc_att_unit.reshape(-1, 1)

# 扩展信号到目标长度
gyo_attack = signal_fill(gyo_att_unit.flatten(), target_length)
acc_attack = signal_fill(acc_att_unit.flatten(), target_length)

# 输出结果形状验证
print("gyo_attack shape:", gyo_attack.shape)
print("acc_attack shape:", acc_attack.shape)


# 将攻击信号添加到原始信号
angularv_attack = angularv.copy()
angulara_attack = angulara.copy()
angularv_attack[:, 0] += gyo_attack
angulara_attack[:, 0] += acc_attack
# 绘制攻击后的信号
plot_signal(timestamps, angularv_attack, angulara_attack)


# 将攻击信号保存到新的 CSV 文件, 格式与原始文件一致
output_file = './data/imu_attack.csv'
df_attack = pd.DataFrame({
    '#timestamp [ns]': timestamps,
    'w_RS_S_x [rad s^-1]': angularv_attack[:, 0],
    'w_RS_S_y [rad s^-1]': angularv_attack[:, 1],
    'w_RS_S_z [rad s^-1]': angularv_attack[:, 2],
    'a_RS_S_x [m s^-2]': angulara_attack[:, 0],
    'a_RS_S_y [m s^-2]': angulara_attack[:, 1],
    'a_RS_S_z [m s^-2]': angulara_attack[:, 2]
})
df_attack.to_csv(output_file, index=False)
print(f"攻击信号已保存到 {output_file}")


