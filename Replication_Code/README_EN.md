# Core methods for the VR evacuation experiment

[Project overview](README.md) · [中文指南](README_CN.md)

The scripts align records, extract measurements for individual trials, estimate gaze density, measure trajectory similarity and model decisions. A trial consists of one participant completing one scenario from `A1`, `A2` and `B1` through `B5`.

## Environment and data

The following commands assume Python 3.12. Install the packages needed for the methods you plan to run.

```bash
python -m pip install numpy pandas==2.2.3 scipy scikit-learn matplotlib openpyxl tqdm fastdtw
python -m pip install pymc arviz
python -m pip install pymer4==0.8.2
```

The second command installs the Bayesian modeling libraries. The third installs the mixed-effects interface, which also requires R, `lme4` and `lmerTest`. The scripts use `pymer4.models.Lmer`. Use pandas 2.2.3 with this interface. The installed pymer4 version calls `DataFrame.applymap`, which is unavailable in pandas 3.0.1.

The [experimental data](https://github.com/thatJasonMao/experiment-a1-source-data-replication) are distributed separately. This package contains no trial data, questionnaire workbooks, model input tables or results. Work on a copy of the data and use consistent participant identifiers in filenames and tables.

**Before running the scripts**  `BaseInfo_Calculation.py` clears existing files from `Results/BaseInfo/` before writing its output. Reserve this folder for generated files. Keep participant identifiers and questionnaire workbooks local.

## Preparing inputs

The project root is the folder containing `Scripts/`. You can start at any step for which the inputs are available.

1. Place `受试者采集数据_长春/`, `受试者采集数据_深圳/` and `受试者采集数据_成都/` in the project root. Each participant folder contains one folder per scenario with Log, Subject, EyeGaze and NPC CSV files. Create `GroupData/`, `Results/` and `Results/BaseInfo/` under the root.
2. Copy [GroupData.py](Scripts/GroupData.py) into each participant folder and run it there. It takes the participant identifier from the second underscore-separated field in the folder name. It uses the movement start and arrival events to align time stamps and writes `GroupData/<participant>_<scenario>.csv`.
3. To build a participant index, place the baseline questionnaire at `问卷数据/基本情况问卷/问卷.xlsx` and run [Build_Global_Reference.py](Scripts/Build_Global_Reference.py). If you already have `Subject_Data_Global_Reference.xlsx`, verify the participant identifiers in column 3 and local folder paths in column 6.
4. [Subject_Leader.py](Scripts/Subject_Leader.py) and [Subject_Destination.py](Scripts/Subject_Destination.py) use the index and event logs to write `Results/Subject_Leader.csv` and `Results/Subject_DP.csv`. The files contain leader labels and decision records, respectively.

## Trial measurements

| Measurement | Script and calculation |
| --- | --- |
| Evacuation time and route length | [ExtractTravelTime.py](Scripts/ExtractTravelTime.py) subtracts the first time stamp from the last. [ExtractMoveDistance.py](Scripts/ExtractMoveDistance.py) sums distances between successive positions. |
| Kinematics | [ExtractAvgSpeed.py](Scripts/ExtractAvgSpeed.py) and [ExtractAvgAcc.py](Scripts/ExtractAvgAcc.py) extract mean speed and planar acceleration. |
| Gaze depth | [ExtractGazePoint.py](Scripts/ExtractGazePoint.py) averages the distance from the participant position to the gaze point across frames within a trial. |
| Gaze path and scan speed | Run [Extract_Full_Gaze_Info_On_All.py](Scripts/Extract_Full_Gaze_Info_On_All.py) first. [GazeRouteDistance.py](Scripts/Analyze_EyeGaze_Index/GazeRouteDistance.py) and [GazeRouteSpeed.py](Scripts/Analyze_EyeGaze_Index/GazeRouteSpeed.py) transform gaze coordinates into the participant’s local frame and compute 3D path length and distance per unit time. |
| Trajectory similarity | [BaseDTW.py](Scripts/BaseDTW.py) applies FastDTW to the participant and leader trajectories in the same trial, with Euclidean distance as the local cost. It skips the leader-free scenario `A1` and writes `Results/TrajDTW.csv`. |

## Gaze clustering and density estimation

Run the extraction script for the gaze target in `Scripts/`. Then launch the clustering script from the folder for the desired scene.

| Target | Extraction script | Clustering script prefix |
| --- | --- | --- |
| All gaze points | `Extract_Full_Gaze_Info_On_All.py` | `OnAll` |
| Environment | `Extract_Full_Gaze_Info_On_Env.py` | `OnEnv` |
| Leader | `Extract_Full_Gaze_Info_On_Leader.py` | `OnLeader` |
| Other simulated pedestrians | `Extract_Full_Gaze_Info_On_NPC.py` | `OnNPC` |

Separate entry points cover [all locations](Scripts/Analyze_EyeGazePattern/), the [concourse](Scripts/Analyze_EyeGazePattern_Hall/), the [platform](Scripts/Analyze_EyeGazePattern_Plat/) and the [aisle](Scripts/Analyze_EyeGazePattern_Aisle/). Select one leader type per run with `--leader`. The available values are `Passenger`, `Robot` and `Security`. The script uses the `B1` column of `Subject_Leader.csv` to select participants before applying the scene filter. Start the following example from the project root.

```bash
cd Scripts/Analyze_EyeGazePattern_Hall
python OnAll_DBSCAN_2D_Hall.py --leader Robot
```

DBSCAN operates on local horizontal coordinates with `eps=0.097` and `min_samples=10`. After removing noise points, the script applies Gaussian kernel density estimation (KDE) and plots 2D contours or a 3D density surface. Figures go to a `Static_DBSCAN_*` subfolder of the working directory. If too few points remain or they are collinear, the script saves just the cluster plot.

## Decision models

Prepare a separate input table for each decision point. Run each script from its own directory to keep inputs and outputs separate.

| Decision point | Long table and mixed-effects logistic regression | Bayesian hierarchical logistic regression |
| --- | --- | --- |
| DP1 | [BuildLongDataChain_DP1.py](Scripts/Analyze_MultiEffectLogit_DP1/BuildLongDataChain_DP1.py) · [GLMM_ExecuteV5_NC.py](Scripts/Analyze_MultiEffectLogit_DP1/GLMM_ExecuteV5_NC.py) | [Bayesian_V8_DP1.py](Scripts/Analyze_Bayesian_DP1/Bayesian_V8_DP1.py) |
| DP2 | [BuildLongDataChain_DP2.py](Scripts/Analyze_MultiEffectLogit_DP2/BuildLongDataChain_DP2.py) · [GLMM_ExecuteV5_1_NC.py](Scripts/Analyze_MultiEffectLogit_DP2/GLMM_ExecuteV5_1_NC.py) | [Bayesian_V8_DP2.py](Scripts/Analyze_Bayesian_DP2/Bayesian_V8_DP2.py) |
| DP3 | [BuildLongDataChain_DP3.py](Scripts/Analyze_MultiEffectLogit_DP3/BuildLongDataChain_DP3.py) · [GLMM_ExecuteV5_NC.py](Scripts/Analyze_MultiEffectLogit_DP3/GLMM_ExecuteV5_NC.py) | [Bayesian_V8_DP3.py](Scripts/Analyze_Bayesian_DP3/Bayesian_V8_DP3.py) |

1. Use `BaseInfo_Calculation.py`, `GSE_Calculation.py` and `ITS_Calculation.py` to extract covariates. Prepare age, gender, preference, experience and scale workbooks using the filenames and column order expected by the long-table script. Check the names and column order of the timestamped exports before use.
2. The long-table script for each decision point joins questionnaire scores, leader labels and decisions into `Data_Chain_Trim.csv`. All three entry points retain the outcome column name `DP1_Result`. Use the outcome for the current decision point. The initial `Level` field contains a scenario code. Replace it with the numeric order in which that participant experienced the scenario before fitting either model.
3. The mixed-effects model reads the `Data_Chain_Trim` sheet in `Final_Data_Chain.xlsx`. Encode following as `1` and not following as `0`. The model uses a participant random intercept and writes fixed-effect estimates, standard errors and an ROC curve to `Results/`.
4. The Bayesian model reads the prepared `Data_Chain_Trim.csv` for the selected decision point. Encode the outcome as `Yes` or `No`. PyMC estimates participant intercepts and regression coefficients. The `Single_Item_Results/` folder contains a posterior summary, ROC and precision–recall curves, and a calibration plot.

Both models evaluate predictions on the observations used for fitting. The curves describe in-sample performance.
