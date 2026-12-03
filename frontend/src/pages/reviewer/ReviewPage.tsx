/**
 * Cổng D – Review theo rủi ro: đỏ 100%, vàng ~20%, xanh ~5%, gold set ~5% trộn ẩn.
 * Trả lại kèm mã lỗi → quay về 3.1. Tỷ lệ lỗi batch tính tự động.
 */
import { useState } from "react";
import { api } from "../../api/client";
import { REVIEW_ERROR_CODES, type ReviewErrorCode } from "../../types";

export default function ReviewPage() {
  const [batchId, setBatchId] = useState(1);
  const [code, setCode] = useState<ReviewErrorCode>("missing_region");
  const [verdict, setVerdict] = useState<unknown>(null);

  return (
    <section>
      <h2>Review (Cổng D)</h2>
      <label>
        Batch <input type="number" value={batchId} onChange={(e) => setBatchId(Number(e.target.value))} />
      </label>
      {/* TODO: hàng đợi review lấy mẫu theo rủi ro + canvas so sánh mask */}
      <div style={{ display: "flex", gap: 8, margin: "16px 0" }}>
        <button>Đạt</button>
        <select value={code} onChange={(e) => setCode(e.target.value as ReviewErrorCode)}>
          {Object.entries(REVIEW_ERROR_CODES).map(([k, v]) => (
            <option key={k} value={k}>{v}</option>
          ))}
        </select>
        <button>Trả lại</button>
      </div>
      <button onClick={async () => setVerdict(await api.batchVerdict(batchId))}>Nghiệm thu batch</button>
      {verdict !== null && <pre>{JSON.stringify(verdict, null, 2)}</pre>}
    </section>
  );
}
