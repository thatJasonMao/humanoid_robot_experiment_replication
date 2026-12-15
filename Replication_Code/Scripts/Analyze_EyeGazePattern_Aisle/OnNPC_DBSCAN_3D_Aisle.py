import argparse
import os
import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from scipy.stats import gaussian_kde
from sklearn.cluster import DBSCAN

epsilon = 0.097

min_samples = 10

sub_folder_path = "Static_DBSCAN_OnNPC_3D"

def get_grand_grand_parent_folder():
    current_script_path = os.path.abspath(__file__)
    current_folder = os.path.dirname(current_script_path)
    parent_folder = os.path.dirname(current_folder)
    grandparent_folder = os.path.dirname(parent_folder)
    return grandparent_folder

def get_raw_data_path():
    target_file_name = get_grand_grand_parent_folder() + os.sep + "GroupData_Gaze_On_NPC_Full_Info"
    return target_file_name

def get_local_position(x_a, y_a, rotation_a, x_b, y_b):
    rotation_rad = np.radians(rotation_a)

    translated_x = x_b - x_a
    translated_y = y_b - y_a

    rotation_matrix = np.array([
        [np.cos(rotation_rad), -np.sin(rotation_rad)],
        [np.sin(rotation_rad), np.cos(rotation_rad)]
    ])

    translated_vector = np.array([translated_x, translated_y])
    local_position = np.dot(rotation_matrix, translated_vector)

    return local_position

def get_data(path):
    raw_infos = []
    try:
        with open(path, 'r', newline='', encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile)
            next(reader)
            for row in reader:
                if len(row) > 1:
                    if "Leader" not in str(row[7]):
                        sub_pos_x = float(row[1])
                        sub_pos_y = float(row[2])
                        sub_pos_z = float(row[3])
                        sub_rot_y = float(row[5])

                        leader_pos_x = float(row[7])
                        leader_pos_y = float(row[8])
                        leader_pos_z = float(row[9])

                        frame_data = [sub_pos_x, sub_pos_y, sub_pos_z, sub_rot_y, leader_pos_x, leader_pos_y, leader_pos_z]
                        if -12 < sub_pos_y < -11.6 and sub_pos_x < -10.5:
                            raw_infos.append(frame_data)
                        if -12 < sub_pos_y < -11.6 and sub_pos_x > 10.5:
                            raw_infos.append(frame_data)
                    else:
                        print(f"Skipping one invalid data entry / 略过一处不合规数据 {path}")
    except:
        print("File read error / 文件读取错误：" + path)
    return raw_infos

def load_points(leader):
    reference = os.path.join(get_grand_grand_parent_folder(), "Results", "Subject_Leader.csv")
    with open(reference, newline="", encoding="utf-8-sig") as stream:
        subjects = {row["SubjectName"] for row in csv.DictReader(stream) if leader in row["B1"]}

    points = []
    for folder, _, filenames in os.walk(get_raw_data_path()):
        for filename in filenames:
            if filename.endswith(".csv") and filename.split("_")[0] in subjects:
                for frame in get_data(os.path.join(folder, filename)):
                    points.append(get_local_position(frame[0], frame[2], frame[3], frame[4], frame[6]))
    return points


def execute_dbscan(data_container, name):
    points = np.array(data_container)

    db = DBSCAN(eps=epsilon, min_samples=min_samples).fit(points)
    labels = db.labels_

    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)

    plt.figure(figsize=(12, 12))
    plt.rcParams['font.sans-serif'] = ['Arial']
    plt.rcParams['font.size'] = 24
    cmap = ListedColormap(['#999999'] + plt.cm.terrain(np.linspace(0, 1, n_clusters)).tolist())

    for cluster_id in range(-1, n_clusters):
        mask = (labels == cluster_id)
        if cluster_id == -1:
            plt.scatter(points[mask, 0], points[mask, 1], c='#999999',
                        s=10, alpha=0.3, label='Noise')
        else:
            plt.scatter(points[mask, 0], points[mask, 1],
                        c=[cmap(cluster_id + 1)],

                        s=10, alpha=0.6, label=f'Cluster {cluster_id}')

    plt.title(f'{name} DBSCAN Clustering', fontsize=45, y=1.05)
    plt.xlabel('X Position', fontsize=40)
    ax = plt.gca()
    ax.yaxis.set_label_coords(-0.12, 0.3)
    plt.ylabel('Y Position', rotation=270, va='top', ha='right', fontsize=40)

    plt.xticks(ticks=[-10, -5, 0, 5, 10], labels=['-10', '-5', '0', '5', '10'], fontsize=40)
    plt.yticks(ticks=[0, 5, 10, 15, 20], labels=['0', '5', '10', '15', '20'], fontsize=40)

    plt.grid(alpha=0.3)
    

    plt.xlim(-10, 10)
    plt.ylim(0, 20)
    plt.gca().set_aspect('equal')

    output_path = f"{sub_folder_path}/{name}_DBSCAN.png"
    plt.savefig(output_path, bbox_inches='tight', dpi=600)
    plt.close()
    print("Clustering scatter plot output complete / 聚类结果散点图输出完成")

    valid_points = points[labels != -1]
    if len(valid_points) < 3 or np.linalg.matrix_rank(valid_points - valid_points[0]) < 2:
        print("KDE skipped. The retained points do not span a plane.")
        return

    plot_density(valid_points, name)


def plot_density(valid_points, name):
    xmin, xmax = -10, 10
    ymin, ymax = 0, 20
    xx, yy = np.mgrid[xmin:xmax:100j, ymin:ymax:100j]
    positions = np.vstack([xx.ravel(), yy.ravel()])

    kernel = gaussian_kde(valid_points.T)
    f = np.reshape(kernel(positions).T, xx.shape)

    fig = plt.figure(figsize=(12, 12))
    plt.rcParams['font.sans-serif'] = ['Arial']
    plt.rcParams['font.size'] = 30
    ax = fig.add_subplot(111, projection='3d')

    surf = ax.plot_surface(xx, yy, f, cmap='gist_earth',
                           rstride=1, cstride=1,
                           linewidth=0, antialiased=True)

    fig.colorbar(surf, shrink=0.75, aspect=12)

    ax.view_init(elev=30, azim=235)
    ax.set_title(f'{name} 3D KDE Visualization', x=0.62)

    ax.xaxis.labelpad = 15

    ax.yaxis.labelpad = 15

    ax.zaxis.labelpad = 25

    ax.zaxis.set_tick_params(pad=10)

    ax.set_xlabel('X Position')
    ax.set_ylabel('Y Position')
    ztext = ax.set_zlabel('Density')
    ax.set_zlim(0, 0.06)

    kde_path = f"{sub_folder_path}/{name}_KDE.png"
    plt.savefig(kde_path, dpi=600, bbox_inches='tight', bbox_extra_artists=[ztext])
    plt.close()
    print("3D KDE plot output complete / 三维KDE图输出完成")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run gaze clustering for one leader type.")
    parser.add_argument("--leader", required=True, choices=("Passenger", "Robot", "Security"))
    args = parser.parse_args()
    points = load_points(args.leader)
    if not points:
        parser.error(f"No matching gaze samples in {get_raw_data_path()}")
    os.makedirs(sub_folder_path, exist_ok=True)
    execute_dbscan(points, args.leader)
