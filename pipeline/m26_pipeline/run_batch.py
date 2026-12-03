"""Chạy Giai đoạn 2 cho một batch: 2.1 → 2.2 → 2.3 → Cổng B → 2.4 → Cổng C → đẩy lên API.

Dùng trong notebook Colab/Kaggle:
    !python -m m26_pipeline.run_batch --batch-id 1 --api https://<space>.hf.space --state /content/drive/m26
"""
import argparse
import os
from pathlib import Path

import requests
from pycocotools import mask as mask_utils

from . import detect, gate_b, gate_c, recover, segment, shard, small_objects


def encode_rle(mask) -> dict:
    import numpy as np

    r = mask_utils.encode(np.asfortranarray(mask.astype("uint8")))
    return {"size": list(r["size"]), "counts": r["counts"].decode()}


def process_image(img, image_id: int, is_night: bool, shard_id: str) -> list[dict]:
    h, w = img.shape[:2]
    det = detect.detect(img)
    rec = recover.recover(img, is_night)
    small_objects.mark_small(det + rec, w, h)
    rep = gate_b.run(det, rec, w, h)
    # TODO: log rep.dropped để truy vết

    segment.set_image(img)  # TODO: upload embedding fp16 lên R2 (storage key: embeddings/{image_id}.npy)
    out = []
    for b in rep.kept:
        res = gate_c.run(segment.segment(b), segment.predict, is_night)
        out.append({
            "image_id": image_id, "category": b.category, "source": b.source, "is_small": b.is_small,
            "bbox": [b.x1, b.y1, b.x2 - b.x1, b.y2 - b.y1], "mask_rle": encode_rle(res.mask),
            "det_score": b.score, "sam_pred_iou": res.sam_pred_iou,
            "box_mask_fit": res.signals.get("box_mask_fit"), "auto_fixed": res.auto_fixed,
            "lane": res.lane, "risk_score": res.risk_score, "flags": b.flags, "shard_id": shard_id,
        })
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch-id", type=int, required=True)
    ap.add_argument("--api", required=True)
    ap.add_argument("--state", type=Path, default=Path("./shards"))
    args = ap.parse_args()
    headers = {"X-Pipeline-Token": os.environ["PIPELINE_TOKEN"]}

    images = requests.get(f"{args.api}/pipeline/batches/{args.batch_id}/images", headers=headers).json()
    by_id = {i["id"]: i for i in images}
    for sid, ids in shard.make_shards(list(by_id)).items():
        if shard.is_done(sid, args.state):
            continue
        payload = []
        for iid in ids:
            img = load_image(by_id[iid]["r2_key"])
            payload += process_image(img, iid, by_id[iid]["time_of_day"] == "night", sid)
        requests.post(f"{args.api}/pipeline/suggestions", json=payload, headers=headers).raise_for_status()
        shard.mark_done(sid, args.state)


def load_image(r2_key: str):
    raise NotImplementedError("TODO: tải ảnh từ R2 (boto3) → numpy RGB")


if __name__ == "__main__":
    main()
