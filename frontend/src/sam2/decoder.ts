/**
 * Decoder SAM2 chạy trên trình duyệt (WebGPU, fallback WASM).
 * Embedding ảnh (fp16) được pipeline tính sẵn và lưu trên R2 → chỉ chạy phần decoder nhẹ tại chỗ,
 * mỗi click dương/âm cho mask mới trong vài chục ms.
 */
import * as ort from "onnxruntime-web";

export interface Prompt {
  points: { x: number; y: number; positive: boolean }[];
  box?: [number, number, number, number]; // xyxy theo toạ độ ảnh gốc
}

let session: ort.InferenceSession | null = null;

export async function loadDecoder(modelUrl: string): Promise<void> {
  if (session) return;
  const providers = "gpu" in navigator ? ["webgpu", "wasm"] : ["wasm"];
  session = await ort.InferenceSession.create(modelUrl, { executionProviders: providers });
}

/** Tải embedding fp16 (.npy) của ảnh từ R2. */
export async function loadEmbedding(url: string): Promise<ort.Tensor> {
  const buf = await (await fetch(url)).arrayBuffer();
  // TODO: parse header .npy (shape) – hiện giả định [1, 256, 64, 64] fp16
  const data = new Uint16Array(buf.slice(128));
  return new ort.Tensor("float16", data, [1, 256, 64, 64]);
}

export async function decode(embedding: ort.Tensor, prompt: Prompt): Promise<ort.Tensor> {
  if (!session) throw new Error("Decoder chưa được load");
  // TODO: chuẩn hoá toạ độ theo kích thước input của SAM2 (1024), ghép box thành 2 điểm nhãn 2/3
  const coords: number[] = [];
  const labels: number[] = [];
  for (const p of prompt.points) {
    coords.push(p.x, p.y);
    labels.push(p.positive ? 1 : 0);
  }
  if (prompt.box) {
    const [x1, y1, x2, y2] = prompt.box;
    coords.push(x1, y1, x2, y2);
    labels.push(2, 3);
  }
  const n = labels.length;
  const out = await session.run({
    image_embed: embedding,
    point_coords: new ort.Tensor("float32", Float32Array.from(coords), [1, n, 2]),
    point_labels: new ort.Tensor("float32", Float32Array.from(labels), [1, n]),
  });
  return out.masks;
}
