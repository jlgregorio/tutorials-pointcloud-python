import os

import numpy as np

# Download S3DIS at https://cvg-data.inf.ethz.ch/s3dis/

# Standard S3DIS semantic labels
class_to_label = {
    "ceiling":0, "floor":1, "wall":2, "beam":3, "column":4, "window":5, 
    "door":6, "table":7, "chair":8, "sofa":9, "bookcase":10, "board":11,
    "clutter":12
}

# Initialize point cloud attributes
points = []
colors = []
object_ids = []
labels = []

# Load object annotations from a selected room
path = "./Stanford3dDataset_v1.2/Area_1/office_1/Annotations"
object_names = {}

for i, filename in enumerate(os.listdir(path)):
    if not filename.endswith(".txt"):
        continue
    
    # Extract point coordinates and RGB colors    
    data = np.loadtxt(os.path.join(path, filename))
    points.append(data[:, :3])
    colors.append(data[:, 3:])
    
    # Assign a unique ID to each object
    id = len(object_names)
    object_names[id] = filename.removesuffix(".txt")
    object_ids.extend([id] * len(data))
    
    # Assign semantic labels based on object classes
    class_name = filename.rsplit("_", 1)[0]
    labels.extend([class_to_label.get(class_name, 12)] * len(data))

# Concatenate point cloud attributes
points = np.vstack(points)
colors = np.vstack(colors)
object_ids = np.array(object_ids)
labels = np.array(labels)

# Extract a region of interest using a bounding box
bb_min = np.array([-17.3,  35.3,   0.0])
bb_max = np.array([-15.2,  36.7,   1.1])
mask = np.all((points >= bb_min) & (points < bb_max), axis=1)
points = points[mask]
colors = colors[mask]
object_ids = object_ids[mask]
labels = labels[mask]

# Reindex object IDs starting from 0
unique_ids, object_ids = np.unique(object_ids, return_inverse=True)
object_names = {i: object_names[old_id] for i, old_id in enumerate(unique_ids)}

# Shift the point cloud origin to its minimum coordinates
points -= points.min(axis=0)

# Save the pointcloud with object IDs and semantic labels
data = np.column_stack([points, colors, object_ids, labels])
np.savetxt(
    "S3DIS_A1_office_1_corner.xyz",
    data,
    fmt=["%.3f", "%.3f", "%.3f", "%d", "%d", "%d", "%d", "%d"],
    header="x y z R G B id label"
)
