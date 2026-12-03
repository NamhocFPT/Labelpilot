/**
 * 3.1 Annotator xác nhận hoặc chỉnh sửa.
 * Hàng đợi đỏ → vàng · click dương/âm, kéo box, bút tô/tẩy · thêm object bị sót, xoá object nhận nhầm.
 * Decoder SAM2 chạy tại chỗ (src/sam2/decoder.ts).
 */
import { useState } from "react";
import { api } from "../../api/client";
import type { QueueObject } from "../../types";

const USER_ID = "annotator-demo"; // TODO: auth

export default function AnnotatePage() {
  const [batchId, setBatchId] = useState(1);
  const [obj, setObj] = useState<QueueObject | null>(null);
  const [clicks, setClicks] = useState(0);

  async function next() {
    const { object } = await api.nextObject(USER_ID, batchId);
    setObj(object);
    setClicks(0);
  }

  return (
    <section>
      <h2>Gán nhãn</h2>
      <label>
        Batch{" "}
        <input type="number" value={batchId} onChange={(e) => setBatchId(Number(e.target.value))} />
      </label>{" "}
      <button onClick={next}>Lấy object tiếp theo</button>

      {obj ? (
        <div style={{ marginTop: 16 }}>
          <p>
            Object #{obj.id} · {obj.category} · <span className={`lane ${obj.lane}`}>{obj.lane}</span>
          </p>
          {/* TODO: components/MaskCanvas – hiển thị ảnh, mask gợi ý, xử lý click → decode() */}
          <div
            style={{ width: 640, height: 360, background: "#222", color: "#aaa", display: "grid", placeItems: "center" }}
            onClick={() => setClicks((c) => c + 1)}
            onContextMenu={(e) => { e.preventDefault(); setClicks((c) => c + 1); }}
          >
            Canvas ảnh + mask (click trái: dương, click phải: âm) · {clicks} click
          </div>
          <div style={{ display: "flex", gap: 8, marginTop: 8 }}>
            <button>Chấp nhận</button>
            <button>Nộp bản sửa</button>
            <button>Thêm object bị sót</button>
            <button>Xoá (nhận nhầm)</button>
          </div>
        </div>
      ) : (
        <p>Chưa có object hoặc hàng đợi trống.</p>
      )}
    </section>
  );
}
