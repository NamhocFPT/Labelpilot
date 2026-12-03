/**
 * 4.2 Báo cáo đánh giá: baseline → pilot (mIoU, clicks/object, time saved),
 * tỷ lệ tự chấp nhận, tỷ lệ lỗi mask xanh, tỷ lệ trả lại. 4.1 tải COCO (mở được trong CVAT).
 */
import { useState } from "react";
import { api } from "../../api/client";

export default function DashboardPage() {
  const [batchId, setBatchId] = useState(1);
  const [stats, setStats] = useState<Record<string, unknown> | null>(null);

  return (
    <section>
      <h2>Dashboard</h2>
      <label>
        Batch <input type="number" value={batchId} onChange={(e) => setBatchId(Number(e.target.value))} />
      </label>{" "}
      <button onClick={async () => setStats(await api.stats(batchId))}>Xem chỉ số</button>{" "}
      <a href={api.exportUrl(batchId)}>Tải COCO (RLE)</a>
      {stats && <pre>{JSON.stringify(stats, null, 2)}</pre>}
    </section>
  );
}
