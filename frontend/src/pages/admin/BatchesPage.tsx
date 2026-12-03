/** 1.1 Admin tạo batch · 1.2 Upload ảnh BDD100K (→ Cổng A ở API). */
import { useEffect, useState } from "react";
import { api } from "../../api/client";
import type { Batch } from "../../types";

export default function BatchesPage() {
  const [batches, setBatches] = useState<Batch[]>([]);
  const [name, setName] = useState("");
  const [target, setTarget] = useState("");
  const [budget, setBudget] = useState<number | "">("");

  const reload = () => api.listBatches().then(setBatches).catch(console.error);
  useEffect(() => void reload(), []);

  async function create() {
    await api.createBatch({ name, target_note: target, budget_hours: budget === "" ? null : budget });
    setName("");
    setTarget("");
    reload();
  }

  async function upload(batchId: number, files: FileList | null) {
    if (!files) return;
    const form = new FormData();
    Array.from(files).forEach((f) => form.append("files", f));
    const report = await api.uploadImages(batchId, form);
    alert(`Cổng A: nhận ${report.accepted}, loại ${report.rejected.length}`);
  }

  return (
    <section>
      <h2>Batch</h2>
      <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
        <input placeholder="Tên batch" value={name} onChange={(e) => setName(e.target.value)} />
        <input
          placeholder="Mục tiêu (vd: người đi bộ nhỏ lúc chạng vạng)"
          value={target}
          onChange={(e) => setTarget(e.target.value)}
        />
        <input
          type="number"
          placeholder="Giờ công"
          value={budget}
          onChange={(e) => setBudget(e.target.value === "" ? "" : Number(e.target.value))}
        />
        <button onClick={create} disabled={!name}>Tạo batch</button>
      </div>
      <table>
        <thead>
          <tr><th>ID</th><th>Tên</th><th>Mục tiêu</th><th>Trạng thái</th><th>Upload</th></tr>
        </thead>
        <tbody>
          {batches.map((b) => (
            <tr key={b.id}>
              <td>{b.id}</td>
              <td>{b.name}</td>
              <td>{b.target_note}</td>
              <td>{b.status}</td>
              <td><input type="file" multiple accept="image/*" onChange={(e) => upload(b.id, e.target.files)} /></td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
