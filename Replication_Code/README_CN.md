# VR 疏散实验核心方法复现指南

[项目首页](README.md) · [English](README_EN.md)

本目录包含数据对齐、单次实验指标提取、眼动聚类、轨迹相似度计算和决策建模脚本。一次实验对应一名受试者在一个关卡中的记录。关卡为 `A1`、`A2` 和 `B1` 至 `B5`。

## 环境与数据

以下命令以 Python 3.12 为例。按所需模块安装依赖。

```bash
python -m pip install numpy pandas==2.2.3 scipy scikit-learn matplotlib openpyxl tqdm fastdtw
python -m pip install pymc arviz
python -m pip install pymer4==0.8.2
```

第二条命令用于贝叶斯模型。第三条命令用于混合效应模型，还需要 R、`lme4` 和 `lmerTest`。此处使用的 `pymer4.models.Lmer` 接口在测试环境中需配合 pandas 2.2.3，pandas 3.0.1 已移除该版本调用的 `DataFrame.applymap`。

[实验源数据](https://github.com/thatJasonMao/experiment-a1-source-data-replication)单独提供。这个代码包不含原始数据、问卷工作簿、建模输入表或运行结果。建议在工作副本中处理数据，各表与文件名应使用一致的受试者标识。

**运行前请注意**　`BaseInfo_Calculation.py` 会先清空 `Results/BaseInfo/` 中已有的文件。请为它使用单独的输出目录，并在本地保管含受试者标识的索引和问卷。

## 数据准备

下文以包含 `Scripts/` 的目录为项目根目录。按所选方法准备输入，已有对应的中间文件时，可以直接进入该步骤。

1. 将采集目录 `受试者采集数据_长春/`、`受试者采集数据_深圳/`、`受试者采集数据_成都/` 放在根目录。每个受试者目录下按关卡存放 Log、Subject、EyeGaze 和 NPC 四类 CSV。先建立 `GroupData/`、`Results/` 和 `Results/BaseInfo/`。
2. 将 [GroupData.py](Scripts/GroupData.py) 复制到每个受试者目录后运行。脚本从所在目录名按下划线切分后的第二段取得受试者标识，依据日志中的移动开始和到达事件对齐时间戳，生成 `GroupData/<受试者标识>_<关卡>.csv`。
3. 需要受试者索引时，将基本情况问卷放在 `问卷数据/基本情况问卷/问卷.xlsx`，运行 [Build_Global_Reference.py](Scripts/Build_Global_Reference.py) 生成 `Subject_Data_Global_Reference.xlsx`。已有索引时，检查第 3 列的标识和第 6 列的本地数据路径。
4. [Subject_Leader.py](Scripts/Subject_Leader.py) 和 [Subject_Destination.py](Scripts/Subject_Destination.py) 读取索引和日志，分别写出 `Results/Subject_Leader.csv` 和 `Results/Subject_DP.csv`。前者提供领导者类型，后者提供决策记录。

## 单次实验指标

| 方法 | 脚本及输出 |
| --- | --- |
| 疏散耗时与路径长度 | [ExtractTravelTime.py](Scripts/ExtractTravelTime.py) 计算首末时间戳之差。[ExtractMoveDistance.py](Scripts/ExtractMoveDistance.py) 累加相邻位置之间的距离。 |
| 运动学 | [ExtractAvgSpeed.py](Scripts/ExtractAvgSpeed.py) 和 [ExtractAvgAcc.py](Scripts/ExtractAvgAcc.py) 提取平均速度与平面加速度。 |
| 注视深度 | [ExtractGazePoint.py](Scripts/ExtractGazePoint.py) 计算每帧受试者位置到注视点的距离，再对本次实验取平均。 |
| 注视路径与扫描速度 | 先运行 [Extract_Full_Gaze_Info_On_All.py](Scripts/Extract_Full_Gaze_Info_On_All.py)。[GazeRouteDistance.py](Scripts/Analyze_EyeGaze_Index/GazeRouteDistance.py) 与 [GazeRouteSpeed.py](Scripts/Analyze_EyeGaze_Index/GazeRouteSpeed.py) 将坐标转到受试者局部坐标系，计算三维路径长度和单位时间内的扫描距离。 |
| 轨迹相似度 | [BaseDTW.py](Scripts/BaseDTW.py) 对同一次实验中受试者与领导者的三维轨迹使用 FastDTW，局部代价为欧氏距离。脚本跳过无领导者的 `A1`，将结果写入 `Results/TrajDTW.csv`。 |

## 眼动聚类与密度估计

先运行相应的提取脚本，再从所需场景的脚本目录中启动聚类。下表中的提取脚本都位于 `Scripts/`。

| 目标 | 提取脚本 | 聚类脚本前缀 |
| --- | --- | --- |
| 全部注视点 | `Extract_Full_Gaze_Info_On_All.py` | `OnAll` |
| 环境 | `Extract_Full_Gaze_Info_On_Env.py` | `OnEnv` |
| 领导者 | `Extract_Full_Gaze_Info_On_Leader.py` | `OnLeader` |
| 其他模拟行人 | `Extract_Full_Gaze_Info_On_NPC.py` | `OnNPC` |

[全场景](Scripts/Analyze_EyeGazePattern/)、[站厅](Scripts/Analyze_EyeGazePattern_Hall/)、[站台](Scripts/Analyze_EyeGazePattern_Plat/)和[通道](Scripts/Analyze_EyeGazePattern_Aisle/)各有独立入口。每次通过 `--leader` 指定 `Passenger`、`Robot` 或 `Security` 中的一种。脚本读取 `Subject_Leader.csv` 的 `B1` 列选择受试者，再按场景筛选坐标。以下示例从项目根目录开始。

```bash
cd Scripts/Analyze_EyeGazePattern_Hall
python OnAll_DBSCAN_2D_Hall.py --leader Robot
```

DBSCAN 在局部水平坐标平面上使用 `eps=0.097` 和 `min_samples=10`。去除噪声点后，脚本用高斯核密度估计（KDE）绘制二维等高线或三维密度曲面。图像保存在当前工作目录的 `Static_DBSCAN_*` 子目录。有效点不足或共线时仅输出聚类图。

## 决策模型

三个决策点分别使用各自的输入表。请在对应脚本所在目录运行，避免同名输入或输出相互覆盖。

| 决策点 | 长表生成与混合效应 Logistic 回归 | 贝叶斯层次 Logistic 回归 |
| --- | --- | --- |
| DP1 | [BuildLongDataChain_DP1.py](Scripts/Analyze_MultiEffectLogit_DP1/BuildLongDataChain_DP1.py) · [GLMM_ExecuteV5_NC.py](Scripts/Analyze_MultiEffectLogit_DP1/GLMM_ExecuteV5_NC.py) | [Bayesian_V8_DP1.py](Scripts/Analyze_Bayesian_DP1/Bayesian_V8_DP1.py) |
| DP2 | [BuildLongDataChain_DP2.py](Scripts/Analyze_MultiEffectLogit_DP2/BuildLongDataChain_DP2.py) · [GLMM_ExecuteV5_1_NC.py](Scripts/Analyze_MultiEffectLogit_DP2/GLMM_ExecuteV5_1_NC.py) | [Bayesian_V8_DP2.py](Scripts/Analyze_Bayesian_DP2/Bayesian_V8_DP2.py) |
| DP3 | [BuildLongDataChain_DP3.py](Scripts/Analyze_MultiEffectLogit_DP3/BuildLongDataChain_DP3.py) · [GLMM_ExecuteV5_NC.py](Scripts/Analyze_MultiEffectLogit_DP3/GLMM_ExecuteV5_NC.py) | [Bayesian_V8_DP3.py](Scripts/Analyze_Bayesian_DP3/Bayesian_V8_DP3.py) |

1. 用 `BaseInfo_Calculation.py`、`GSE_Calculation.py` 和 `ITS_Calculation.py` 提取协变量。按长表脚本开头的文件路径与读取函数要求，准备年龄、性别、偏好、经验和量表工作簿。脚本读取指定列，自动生成的带时间戳文件需要先核对列顺序和名称。
2. 用对应决策点的长表脚本将问卷、领导者类型和决策记录合并为 `Data_Chain_Trim.csv`。三个模型入口沿用列名 `DP1_Result`，其内容必须来自当前决策点。长表中的 `Level` 初始为场景代码，建模前应根据每名受试者的实际实验顺序填入数值序号。
3. 混合效应模型读取 `Final_Data_Chain.xlsx` 中的 `Data_Chain_Trim` 工作表，结果列用 `1` 和 `0` 分别表示跟随和未跟随。模型包含受试者随机截距，输出固定效应估计、标准误和 ROC 曲线至 `Results/`。
4. 贝叶斯模型读取当前决策点的 `Data_Chain_Trim.csv`，结果列用 `Yes` 和 `No`。PyMC 估计受试者随机截距与回归系数，`Single_Item_Results/` 中保存后验摘要、ROC、精确率–召回率曲线及校准曲线。

两个模型都使用同一批拟合数据绘制预测曲线。这些曲线描述样本内表现。
