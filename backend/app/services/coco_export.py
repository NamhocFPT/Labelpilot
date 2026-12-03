"""Xuất COCO với mask RLE – mở được trong CVAT. Chỉ xuất batch đã qua Cổng D."""


def build_coco(images: list[dict], annotations: list[dict], classes: list[str]) -> dict:
    """
    images:      [{'id', 'file_name', 'width', 'height'}]
    annotations: [{'id', 'image_id', 'category', 'bbox', 'mask_rle': {'size', 'counts'}, 'area'}]
    """
    cat_ids = {name: i + 1 for i, name in enumerate(classes)}
    return {
        "info": {"description": "M26 SAM2 assisted segmentation – BDD100K"},
        "categories": [{"id": cid, "name": n, "supercategory": ""} for n, cid in cat_ids.items()],
        "images": images,
        "annotations": [
            {
                "id": a["id"],
                "image_id": a["image_id"],
                "category_id": cat_ids[a["category"]],
                "bbox": a["bbox"],
                "area": a["area"],
                "segmentation": a["mask_rle"],
                "iscrowd": 1,  # CVAT đọc RLE khi iscrowd=1
            }
            for a in annotations
        ],
    }
