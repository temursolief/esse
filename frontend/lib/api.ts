import type { EssayAnalysis, HistoryItem, TaskType } from "@/lib/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function analyzeEssay(payload: { task_type: TaskType; prompt: string; essay: string }): Promise<EssayAnalysis> {
  const response = await fetch(`${API_URL}/api/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || "Unable to analyze essay");
  }

  return response.json();
}

export async function getHistory(): Promise<HistoryItem[]> {
  const response = await fetch(`${API_URL}/api/history`, { cache: "no-store" });
  if (!response.ok) {
    return [];
  }
  return response.json();
}
