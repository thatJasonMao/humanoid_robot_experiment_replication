# VR evacuation experiment

[English guide](README_EN.md) · [中文指南](README_CN.md)

This repository contains Python scripts for the core methods used in a virtual reality evacuation study. The scripts align participant, gaze and simulated pedestrian records, extract measurements for each trial and model route choices at three decision points.

| Method | Entry point |
| --- | --- |
| Time alignment and participant indexing | [GroupData.py](Scripts/GroupData.py) and [Build_Global_Reference.py](Scripts/Build_Global_Reference.py) |
| Gaze clustering and density estimation | [DBSCAN and KDE](Scripts/Analyze_EyeGazePattern/) |
| Gaze scan speed | [GazeRouteSpeed.py](Scripts/Analyze_EyeGaze_Index/GazeRouteSpeed.py) |
| Participant and leader trajectory alignment | [BaseDTW.py](Scripts/BaseDTW.py) |
| Decision models at DP1, DP2 and DP3 | [Mixed-effects logistic regression](README_EN.md#decision-models) and [Bayesian logistic regression](README_EN.md#decision-models) |

The [experimental data repository](https://github.com/thatJasonMao/experiment-a1-source-data-replication) is separate. This package contains source code and documentation only. Some scripts also require questionnaire workbooks, a participant index or prepared decision tables. See the guides for the input formats and working directories.

## License

The code is distributed under the MIT License.
