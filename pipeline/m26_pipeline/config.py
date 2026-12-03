import json
from pathlib import Path

_CONSTANTS = Path(__file__).resolve().parents[2] / "shared" / "constants.json"
CONSTANTS = json.loads(_CONSTANTS.read_text(encoding="utf-8"))

CLASSES: list[str] = CONSTANTS["classes"]
SMALL_AREA = CONSTANTS["small_object_area_px"]  # 32×32

# 2.1 YOLO-World
DET_CONF = 0.25
YOLO_WORLD_WEIGHTS = "yolov8x-worldv2.pt"
# YOLO-World prompt: dùng "person" cho pedestrian; rider suy ra bằng luật
DET_PROMPTS = ["person", "car", "truck", "bus", "train", "motorcycle", "bicycle"]

# 2.2 tìm lại đối tượng bị bỏ sót
RECOVER_CONF = 0.08
TILE_GRID = (2, 2)
TILE_OVERLAP = 0.2
NIGHT_GAMMA = 0.6

# 2.3 vật nhỏ
SMALL_CROP_SCALE = 4.0

# 2.4 SAM2
SAM2_CHECKPOINT = "sam2.1_hiera_large.pt"
SAM2_CONFIG = "configs/sam2.1/sam2.1_hiera_l.yaml"

# Cổng B
NMS_IOU = 0.6
RECOVERED_MAX_IOU = CONSTANTS["thresholds"]["gate_b_recovered_max_iou"]

# Cổng C – giá trị khởi đầu, hiệu chỉnh trên val có GT
C1_MIN_FILL = 0.25          # mask/box quá ít
C1_MAX_OUTSIDE = 0.10       # tỷ lệ mask tràn ra ngoài box
C1_MIN_BBOX_IOU = 0.7       # khung bao của mask so với box
C1_MAX_COMPONENTS = 3       # mask vỡ nhiều mảnh
C2_MAX_ROUNDS = CONSTANTS["thresholds"]["gate_c_max_point_rounds"]
C3_GOOD = {"det_score": 0.5, "sam_pred_iou": 0.85, "box_mask_fit": 0.8}

# Shard
SHARD_SIZE = 200
