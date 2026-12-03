import type { Batch, EditEvent, MaskRLE, QueueObject, ReviewErrorCode } from "../types";

const BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
  });
  if (!res.ok) throw new Error(`${res.status} ${await res.text()}`);
  return res.json() as Promise<T>;
}

export const api = {
  // Giai đoạn 1
  listBatches: () => req<Batch[]>("/batches"),
  createBatch: (b: Omit<Batch, "id" | "status">) =>
    req<Batch>("/batches", { method: "POST", body: JSON.stringify(b) }),
  uploadImages: (batchId: number, form: FormData) =>
    fetch(`${BASE}/batches/${batchId}/images`, { method: "POST", body: form }).then((r) => r.json()),

  // Giai đoạn 3.1
  nextObject: (userId: string, batchId: number) =>
    req<{ object: QueueObject | null }>(
      `/queue/next?user_id=${encodeURIComponent(userId)}&batch_id=${batchId}`,
      { method: "POST" },
    ),
  submitAnnotation: (body: {
    object_id: number;
    session_id: number;
    category: string;
    mask_rle: MaskRLE;
    clicks: number;
    duration_ms: number;
  }) => req<{ annotation_id: number }>("/annotations", { method: "POST", body: JSON.stringify(body) }),
  logEvents: (events: (EditEvent & { session_id: number; object_id: number })[]) =>
    req("/events", { method: "POST", body: JSON.stringify(events) }),

  // Cổng D
  submitReview: (reviewerId: string, body: {
    object_id: number;
    annotation_id: number;
    passed: boolean;
    error_code?: ReviewErrorCode;
  }) => req(`/reviews?reviewer_id=${encodeURIComponent(reviewerId)}`, {
    method: "POST",
    body: JSON.stringify(body),
  }),
  batchVerdict: (batchId: number) => req(`/reviews/batches/${batchId}/verdict`, { method: "POST" }),

  // Giai đoạn 4
  stats: (batchId: number) => req<Record<string, unknown>>(`/stats/batches/${batchId}`),
  exportUrl: (batchId: number) => `${BASE}/batches/${batchId}/export/coco`,
};
