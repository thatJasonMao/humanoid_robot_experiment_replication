# VR Evacuation Experiment — Project Guide

## 1. Overview

This virtual reality (VR) experiment examines how the presence of a leader influences evacuation decisions and behavior. The records include runtime logs, eye-tracking measurements, NPC simulations, and participant movement trajectories.

Experiments were conducted at three sites — Changchun, Shenzhen, and Chengdu. Participants were assigned to one of three groups based on leader type: Passenger, Robot, and Security, covering 7 levels from A1 through B5.

**Privacy Notice**

- Participant names, machine identifiers, and other personal identifiers were replaced with MD5 hashes before the files were shared. The published files contain no personally identifiable information.
- Questionnaire data containing private participant information (such as individual experiences, personality traits, emotional assessments, etc.) is excluded from the scope of this public data disclosure. Please contact the authors if access to such data is required.

The data is organized into the following core sections:

- **Participant data** are organized by collection site (Changchun, Shenzhen, or Chengdu). Each participant’s folder contains records for the levels they took part in.
- **Data File Types**: Each level contains 4 types of CSV source files: runtime logs (Log_Info), eye-tracking data (EyeGaze_Simulation_Info), NPC simulation data (NPC_Simulation_Info), and subject movement data (Subject_Simulation_Info).
- **Metadata** for each participant are stored in `BasicInfo.txt`.

---

## 2. Quick Start

### 2.1 Viewing Experiment Records

You can open the CSV and TXT files with the following tools.

- Any text editor (e.g., VS Code, Notepad++)
- Excel or WPS (native CSV support)
- Python (pandas library)
- R (readr / data.table packages)

### 2.2 Locating Experiment Records

Open the folder for the collection site, select a participant, and then open the folder for the desired level. For example, the A1 records for participant 1 in Chengdu are in `受试者采集数据_成都/1_8ef9d9c0142b2640/A1/`.

### 2.3 Data Reading Example

Reading the Log data for a single level using Python:

```python
import pandas as pd

log_df = pd.read_csv(
    "受试者采集数据_成都/1_8ef9d9c0142b2640/A1/A1_Log_Info_2025_01_15_10_55_13.csv"
)
print(log_df.head())
```

---

## 3. Python Tools

Choose the packages you need for reading, processing, or exporting the records.

| Package | Version | Purpose |
|---------|---------|---------|
| pandas | - | CSV data loading and processing |
| numpy | - | Numerical computing |
| openpyxl | - | Optional, Excel format export |

---

## 4. Development Milestones

| Stage | Date | Milestone | Key Deliverables |
|-------|------|-----------|-----------------|
| **M1** | 2026-05-12 | Project Initialization & Chengdu Data | Records from Chengdu were anonymized and uploaded |
| **M2** | 2026-05-12 | Shenzhen Data | Records from Shenzhen were anonymized and uploaded |
| **M3** | 2026-05-12 | Changchun Data | Records from Changchun were anonymized and uploaded |
| **M4** | 2026-05-12 | Project Documentation | README.md / README_CN.md / README_EN.md documentation completed |

> First commit: 2026-05-12 14:43 | Last commit: 2026-05-12 23:27

---

## 5. Data Directory & File Descriptions

### 5.1 Top-Level Directory Structure

```
Replication/
├── 受试者采集数据_长春/       # Changchun site participant data
├── 受试者采集数据_深圳/       # Shenzhen site participant data
├── 受试者采集数据_成都/       # Chengdu site participant data
├── README.md                   # Project overview
├── README_CN.md                # Chinese project guide
└── README_EN.md                # English project guide (this file)
```

### 5.2 Participant Data Directory

#### Naming Convention

Each participant's data directory follows this naming convention:

```
<N>_<MD5_hash>
```

Where `<N>` is the collection index and `<MD5_hash>` is the MD5-anonymized value of the participant's name.

Example: `1_8ef9d9c0142b2640` denotes participant index 1.

#### Subdirectory Structure

```
<N>_<MD5_hash>/
├── A1/                                                  # Level A1 data
│   ├── A1_Log_Info_<timestamp>.csv                      # Runtime log
│   ├── A1_EyeGaze_Simulation_Info_<timestamp>.csv       # Eye-tracking data
│   ├── A1_NPC_Simulation_Info_<timestamp>.csv           # NPC simulation data
│   └── A1_Subject_Simulation_Info_<timestamp>.csv       # Subject movement data
├── A2/                                                  # Level A2 data
│   └── ...
├── B1/                                                  # Level B1 data
│   └── ...
├── B2/                                                  # Level B2 data
│   └── ...
├── B3/                                                  # Level B3 data
│   └── ...
├── B4/                                                  # Level B4 data
│   └── ...
├── B5/                                                  # Level B5 data
│   └── ...
└── BasicInfo.txt                                        # Anonymized basic participant info
```

### 5.3 CSV Data File Descriptions

The 4 types of CSV files found within each level directory are described below:

| File Type | Filename Pattern | Description |
|-----------|-----------------|-------------|
| **Log_Info** | `<Level>_Log_Info_<timestamp>.csv` | VR experiment runtime log, containing system initialization records, level events, subject state changes — the core data source for determining the experimental time window |
| **EyeGaze_Simulation_Info** | `<Level>_EyeGaze_Simulation_Info_<timestamp>.csv` | Eye-tracking data, including gaze origin, gaze direction, gaze target classification — used for eye-movement behavior analysis |
| **NPC_Simulation_Info** | `<Level>_NPC_Simulation_Info_<timestamp>.csv` | NPC simulation data, containing position, orientation, and other state information for all NPC entities in the scene |
| **Subject_Simulation_Info** | `<Level>_Subject_Simulation_Info_<timestamp>.csv` | Subject movement simulation data, containing the participant's position, velocity, acceleration, orientation, and other kinematic state information within the VR scene |

### 5.4 Metadata File Descriptions

#### BasicInfo.txt

- **Purpose**: Records basic information for a single participant, serving as participant metadata index.
- **Included Fields**:
  - 路径初始化时间 (Path initialization time): Start time of experimental data recording
  - 机器码 (Machine code): Computer identifier used by the participant (anonymized)
  - 受试者中文名 / 英文名 (Participant name): Participant names (replaced with MD5 hash values)
  - 设备型号 (Device model): VR equipment information
  - 显卡信息 / 处理器信息 (GPU / CPU info): Hardware configuration of the participant's machine
- **Privacy Note**: The end of the file explicitly states `[隐私保护] 受试者姓名已替换为MD5哈希值` (Privacy protection: participant names replaced with MD5 hashes).

### 5.5 Level Scene Descriptions

The experimental design includes 7 levels, with the following scene characteristics:

| Level | Scene Environment | Data Collection Notes |
|-------|------------------|-----------------------|
| A1 | Indoor corridor + platform area | Participant starts from origin, traverses corridor and platform to reach decision points |
| A2 | Indoor corridor + platform area (variant) | Similar layout to A1 with different event configurations |
| B1 | Aisle area | Participant navigates aisle environment, facing evacuation decisions |
| B2 | Aisle area (variant) | Different event settings within the aisle environment |
| B3 | Aisle area (variant) | Further variation to examine different experimental conditions |
| B4 | Aisle area (variant) | Continued variant settings |
| B5 | Aisle area (variant) | Final level, capturing the complete evacuation process data |

### 5.6 Collection Sites and Directories

| City | Directory Name |
|------|----------------|
| Changchun | `受试者采集数据_长春` |
| Shenzhen | `受试者采集数据_深圳` |
| Chengdu | `受试者采集数据_成都` |

- The levels each participant took part in varied according to the experimental schedule.
- Each participant was assigned to one of three groups based on leader type (Passenger, Robot, or Security).

---

## 6. Data Usage Recommendations

1. **Time Window Determination**: It is recommended to use the "Unfreeze Subject Agent Move" and "Subject Agent Has Arrive" events in the `Log_Info` file as boundaries to determine the valid analysis time window for each level.
2. **Multi-Source Data Alignment**: Use timestamps to align the four types of CSV records within each level, then merge them into a frame-by-frame table.
3. **Hardware Environment Differences**: The hardware configurations (GPU, CPU) used by different participants may vary. It is recommended to include hardware information as a covariate when analyzing performance-related metrics.

---

## License

This project is licensed under the MIT License.
