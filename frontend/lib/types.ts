export type TaskType = "Task 1 Academic" | "Task 1 GT" | "Task 2";

export type CriterionScores = {
  TR: number;
  CC: number;
  LR: number;
  GRA: number;
  overall: number;
};

export type CriterionFeedback = {
  strengths: string[];
  weaknesses: string[];
  how_to_improve: string[];
};

export type ErrorAnnotation = {
  sentence: string;
  start: number | null;
  end: number | null;
  error: string;
  explanation: string;
  suggestion: string;
  severity: "low" | "medium" | "high";
};

export type EssayAnalysis = {
  id: number | null;
  scores: CriterionScores;
  feedback: Record<string, CriterionFeedback>;
  annotations: ErrorAnnotation[];
  improved_version: string;
  vocabulary: {
    range_level: string;
    strong_words: string[];
    overused_words: string[];
    collocation_notes: string[];
    upgrade_suggestions: string[];
  };
  grammar: {
    accuracy_level: string;
    complex_structures: string[];
    recurring_errors: string[];
    punctuation_notes: string[];
  };
  recommendations: Array<{ title: string; action: string; priority: "high" | "medium" | "low" }>;
  comparisons: Array<{ title: string; source: string; text: string; score: number }>;
  response_time_ms: number;
  model_used: string;
  is_fallback: boolean;
};

export type HistoryItem = {
  id: number;
  task_type: string;
  prompt: string;
  essay_preview: string;
  overall: number;
  created_at: string;
};
