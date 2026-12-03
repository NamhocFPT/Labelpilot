import constants from "@shared/constants.json";

export type Category = (typeof constants.classes)[number];
export type Lane = "green" | "yellow" | "red";
export type ReviewErrorCode = keyof typeof constants.review_error_codes;

export const CLASSES = constants.classes;
export const REVIEW_ERROR_CODES = constants.review_error_codes;

export interface Batch {
  id: number;
  name: string;
  target_note?: string | null;
  budget_hours?: number | null;
  status: string;
}

export interface QueueObject {
  id: number;
  image_id: number;
  category: Category;
  lane: Lane;
}

export interface MaskRLE {
  size: [number, number];
  counts: string;
}

/** Thao tác của annotator – ghi vào bảng events (append-only). */
export type EditEvent =
  | { type: "click_pos" | "click_neg"; payload: { x: number; y: number } }
  | { type: "box_drag"; payload: { box: [number, number, number, number] } }
  | { type: "brush" | "erase"; payload: { radius: number } }
  | { type: "add_object" | "delete_object"; payload: Record<string, unknown> };
