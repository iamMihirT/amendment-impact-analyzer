import { CompareResult } from "./types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function compareDocuments(
  baseFile: File,
  amendmentFile: File
): Promise<CompareResult> {
  const form = new FormData();
  form.append("base_file", baseFile);
  form.append("amendment_file", amendmentFile);

  const res = await fetch(`${API_URL}/api/compare`, {
    method: "POST",
    body: form,
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Compare failed (${res.status}): ${text}`);
  }

  return res.json();
}
