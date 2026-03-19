1. 在Windows端打开Xlaunch，选择multiple windows，Display number填写10，点击下一页，选择start no client，点击下一页，勾选Disable access control，点击下一页，点击完成

2. 在wsl中执行export DISPLAY=$(cat /etc/resolv.conf | grep nameserver | awk '{print $2}'):10

3. 在wsl中执行xclock，如果出现时钟窗口，说明正常

4. cd /home/{username}/kimera-vio

5. 运行./kimera_vio_docker.bash，进入docker容器

6. 此时，在docker容器的root路径下可以查看源代码

7. 执行以下命令，运行SLAM仿真

```
cd Kimera-VIO
bash ./scripts/stereoVIOEuroc.bash -p "/data/datasets/Euroc/V2_01_easy" -log
```

8. 运行完毕后，在docker容器的/root/Kimera-VIO/output_logs/traj_vio.csv中可以看到记录的轨迹信息

traj_vio.csv中的字段含义

| 字段名      | 含义               | 类型/单位                                           |
| ----------- | ------------------ | --------------------------------------------------- |
| `timestamp` | 时间戳             | 秒（s），通常是 Unix 时间戳或系统内部时间           |
| `x`         | 位置 X 坐标        | 米（m），相对于世界坐标系的平移量                   |
| `y`         | 位置 Y 坐标        | 米（m）                                             |
| `z`         | 位置 Z 坐标        | 米（m）                                             |
| `qw`        | 四元数 w 分量      | 描述姿态（方向）的旋转部分，四元数格式 (w, x, y, z) |
| `qx`        | 四元数 x 分量      | -                                                   |
| `qy`        | 四元数 y 分量      | -                                                   |
| `qz`        | 四元数 z 分量      | -                                                   |
| `vx`        | 速度 X 分量        | 米每秒（m/s），在世界坐标系下的线速度               |
| `vy`        | 速度 Y 分量        | 米每秒（m/s）                                       |
| `vz`        | 速度 Z 分量        | 米每秒（m/s）                                       |
| `bgx`       | IMU 陀螺仪偏置 X   | 弧度每秒（rad/s），表示 IMU 陀螺仪的零偏误差        |
| `bgy`       | IMU 陀螺仪偏置 Y   | 弧度每秒（rad/s）                                   |
| `bgz`       | IMU 陀螺仪偏置 Z   | 弧度每秒（rad/s）                                   |
| `bax`       | IMU 加速度计偏置 X | 米每二次方秒（m/s²），表示加速度计的零偏误差        |
| `bay`       | IMU 加速度计偏置 Y | 米每二次方秒（m/s²）                                |
| `baz`       | IMU 加速度计偏置 Z | 米每二次方秒（m/s²）                                |



注意：运行前，请将数据集放在wsl的/data/datasets/Euroc路径下





# 数据绘图与误差分析

1. 将docker中的/root/Kimera-VIO/output_logs/traj_vio.csv复制到Windows端的Kimera-vio/output_logs/exp中

2. 将WSL中的\\wsl.localhost\Ubuntu\data\datasets\Euroc\V2_01_easy\mav0\state_groundtruth_estimate0\data.csv复制到Windows端的Kimera-vio/output_logs/exp中，作为ground_truth.csv
3. 修改/output_logs/plot_traj.py的est_csv_file和truth_csv_file路径，执行plot_traj.py





ground_truth.csv中的各个字段含义

| 字段名                                   | 单位                 | 含义                                 | 说明                                                         |
| ---------------------------------------- | -------------------- | ------------------------------------ | ------------------------------------------------------------ |
| `timestamp`                              | 微秒（μs）           | 时间戳                               | Unix 时间戳，微秒级精度                                      |
| `p_RS_R_x`, `p_RS_R_y`, `p_RS_R_z`       | 米（m）              | 位置（Position）                     | 相机/机体在世界坐标系 R 下的位置（x, y, z）                  |
| `q_RS_w`, `q_RS_x`, `q_RS_y`, `q_RS_z`   | -                    | 四元数姿态（Orientation）            | 描述从世界坐标系 R 到相机坐标系 S 的旋转，四元数形式 `(w, x, y, z)` |
| `v_RS_R_x`, `v_RS_R_y`, `v_RS_R_z`       | 米每秒（m/s）        | 速度（Velocity）                     | 在世界坐标系 R 下的速度                                      |
| `b_w_RS_S_x`, `b_w_RS_S_y`, `b_w_RS_S_z` | 弧度每秒（rad/s）    | 陀螺仪偏置（Bias of Angular Rate）   | IMU 角速度偏置，在 S 坐标系下（即 IMU 坐标系）               |
| `b_a_RS_S_x`, `b_a_RS_S_y`, `b_a_RS_S_z` | 米每二次方秒（m/s²） | 加速度计偏置（Bias of Acceleration） | IMU 加速度偏置，在 S 坐标系下                                |







# 向IMU数据中叠加攻击数据

1. 调整Windows端的Kimera-vio/data/change_imu.py中的攻击参数，攻击频率和起始幅值
2. 执行change_imu.py
3. 将产出的imu_attack.csv复制到WSL的\\wsl.localhost\Ubuntu\data\datasets\Euroc\V2_01_easy\mav0\imu0，并重命名为data.csv





