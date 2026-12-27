# 基本流程

基本策略为先训练再生成：

1. 人类收集原始数据
2. 利用这些数据为强化学习提供先验信息，降低机器人随机探索的难度
3. 在线强化学习
	- `RFCL`: 由终到始
	- `RLPD`: 由始到终
4. 得到模型
5. 用模型并行生成数据
6. 构建数据集


也可以跳过训练阶段直接用开源模型在仿真环境中批量生成轨迹

# 数据集格式

根据官方接口，生成的数据集采用`HDF5(.h5)`储存轨迹数据，`JSON(.json)`储存环境配置和轨迹元数据

`HDF5`数据是具身智能数据集的常见格式
- 二进制文件格式
- 文件内部自带文件夹结构的小型数据库
- 可以同时存储图片、矩阵、数值和时间序列

例子：
[`PickCube-v1`(Open-sourced by UCSD)](https://huggingface.co/datasets/haosulab/ManiSkill/tree/main/demos/PickCube-v1/teleop)

[10条人工遥操作成功轨迹](https://huggingface.co/datasets/haosulab/ManiSkill/blob/main/demos/PickCube-v1/teleop/trajectory.json?utm_source=chatgpt.com)

`trajectory.h5`

| 轨迹编号   | 动作步数 | 是否成功 |
| ------ | ---: | ---- |
| traj_0 |  105 | True |
| traj_1 |  112 | True |
| traj_2 |   82 | True |
| traj_3 |  105 | True |
| traj_4 |  132 | True |
| traj_5 |  119 | True |
| traj_6 |  106 | True |
| traj_7 |  114 | True |
| traj_8 |   82 | True |
| traj_9 |  101 | True |

展开其中一条轨迹 `traj_0`（机械臂拿方块）

| 时间步 | RGB 图片     | 机械臂末端坐标  | 方块坐标    | 动作含义 | 成功    |
| --- | ---------- | -------- | ------- | ---- | ----- |
| 0   | `rgb[0]`   | (0,0,10) | (5,5,0) | 静止   | False |
| 20  | `rgb[20]`  | (3,3,8)  | (5,5,0) | 靠近方块 | False |
| 40  | `rgb[40]`  | (5,5,1)  | (5,5,0) | 下降   | False |
| 60  | `rgb[60]`  | (5,5,0)  | (5,5,0) | 闭合夹爪 | False |
| 80  | `rgb[80]`  | (5,5,5)  | (5,5,5) | 抬起方块 | False |
| 105 | `rgb[105]` | (8,8,5)  | (8,8,5) | 到达目标 | True  |
其中每个`rgb[t]`都是一张真实存储在`HDF5`中的图片数组，例如`(128, 128, 3)`

可以把整个 `.h5` 文件理解成一个嵌套字典：

```
dataset = {
    "traj_0": {
        "actions": [...],       # 105步动作
        "env_states": {...},    # 106个环境状态
        "success": [...],       # 每一步是否成功
        "terminated": [...],    # 是否结束
        "truncated": [...]      # 是否超时
    },
    "traj_1": {...},
    "traj_2": {...},
    # ...
    "traj_9": {...}
}
```


- 一条轨迹：一次完整的操作过程
- 一个数据集：就是大量操作过程（轨迹）的集合。

| `JSON`（元数据） | HDF5（轨迹数据）     |
| ----------- | -------------- |
| 任务名称是什么     | 每一步方块在哪里       |
| 使用什么控制模式    | 每一步机械臂如何移动     |
| 随机种子是多少     | 每一步关节的角度       |
| 总共执行了105步   | 这105步分别执行了什么动作 |
| 最终是否成功      | 每一步是否达到成功条件    |

JSON 主要有四个作用：

- **数据筛选**：快速找到成功的轨迹。
- **数据索引**：知道有哪些轨迹、每条轨迹有多少步。
- **环境复现**：利用随机种子和环境配置重建仿真场景。
- **数据管理**：记录任务类型、控制方式和数据来源。

从数据集构建的角度，我们只需要考虑两个问题：

- 如何构建HDF5?
- 如何构建JSON？

# 构建数据集

1. **创建环境**：在 ManiSkill3 中创建 `PickCube-v1` 仿真环境（也可以选别的仿真环境）。
2. **加载模型**：加载已经训练好的模型权重，并设置匹配的输入和控制方式。
3. **开启录制**：使用官方 `RecordEpisode` 接口，设置 `save_trajectory=True`。
4. **初始化场景**：随机生成方块位置和目标位置。
5. **模型推理**：将当前环境的观测数据输入模型，得到下一步动作。
6. **执行动作**：让仿真机器人执行动作，ManiSkill3 自动记录相关数据。
7. **循环执行**：重复推理和执行，直到任务成功或超时。
8. **批量生成**：重新初始化场景，重复上述过程，生成大量轨迹。
9. **保存文件**：关闭环境，完成 `trajectory.h5` 和 `trajectory.json` 文件的写入。


# 仿真环境

### 1. 基础机械臂操作

| 环境名称               | 任务       |
| ------------------ | -------- |
| `PushCube-v1`      | 推动方块     |
| `PullCube-v1`      | 拉动方块     |
| `StackCube-v1`     | 堆叠两个方块   |
| `StackPyramid-v1`  | 用积木搭金字塔  |
| `RollBall-v1`      | 将球滚到指定位置 |
| `PlaceSphere-v1`   | 将球放入容器   |
| `PickSingleYCB-v1` | 抓取随机日常物品 |

### 2. 精细操作与工具使用

|环境名称|任务|
|---|---|
|`PegInsertionSide-v1`|将插销插入孔中|
|`PlugCharger-v1`|插入充电器|
|`TurnFaucet-v1`|转动水龙头|
|`PullCubeTool-v1`|使用工具拉回方块|
|`AssemblingKits-v1`|将不同形状的零件放入对应凹槽|
|`OpenCabinetDrawer-v1`|拉开柜子抽屉|

### 3. 双机械臂协作

| 环境名称                   | 任务          |
| ---------------------- | ----------- |
| `TwoRobotPickCube-v1`  | 两个机械臂接力传递方块 |
| `TwoRobotStackCube-v1` | 两个机械臂合作堆叠方块 |

### 4. 人形与四足机器人

| 环境名称                           | 任务                |
| ------------------------------ | ----------------- |
| `UnitreeG1PlaceAppleInBowl-v1` | 宇树 G1 将苹果放入碗中     |
| `UnitreeG1TransportBox-v1`     | 宇树 G1 在两张桌子之间搬运箱子 |
| `AnymalC-Reach-v1`             | 四足机器人走到指定位置       |
| `AnymalC-Spin-v1`              | 四足机器人原地旋转         |

# 演示

单机械臂夹起来并且放下：
```cmd
cd /d "%MANISKILL_PROJECT_DIR%"
.\.venv\Scripts\python.exe main.py --viewer --rgb --steps 200
```

双机械臂协作：
```cmd
cd /d "%MANISKILL_PROJECT_DIR%"
.\.venv\Scripts\python.exe main.py --env TwoRobotPickCube-v1 --viewer --rgb --steps 500
```


- 步数可以自由设置为任意正整数
- 机器人控制算法和数据采集管道解耦

> 本文仅保留仿真、数据格式和公开环境示例。项目内部设计及开发计划未公开。
