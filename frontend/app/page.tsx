"use client";

import * as Select from "@radix-ui/react-select";
import * as Tabs from "@radix-ui/react-tabs";
import { AlertCircle, BarChart3, BookOpenCheck, Check, ChevronDown, Clock, FileText, Loader2, Sparkles } from "lucide-react";
import { FormEvent, useMemo, useState } from "react";

import { analyzeEssay } from "@/lib/api";
import type { EssayAnalysis, TaskType } from "@/lib/types";
import { Button, Input, Label, Panel } from "@/components/ui";

const sampleEssay = `Some people believe that governments should spend more money on public transport than roads. I agree to a large extent because trains and buses can move more people with less pollution.

Firstly, public transport reduces traffic in crowded cities. If commuters can use reliable metro systems, they do not need to drive private cars every day. This improves air quality and saves time for workers.

However, roads are still important for rural communities and emergency services. Therefore, governments should not ignore roads completely. The best solution is to invest more in public transport in urban areas while maintaining essential road networks.`;

const taskTypes: TaskType[] = ["Task 2", "Task 1 Academic", "Task 1 GT"];

export default function Home() {
  const [taskType, setTaskType] = useState<TaskType>("Task 2");
  const [prompt, setPrompt] = useState("Some people believe that governments should spend more money on public transport than roads. To what extent do you agree or disagree?");
  const [essay, setEssay] = useState(sampleEssay);
  const [analysis, setAnalysis] = useState<EssayAnalysis | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const wordCount = useMemo(() => essay.trim().split(/\s+/).filter(Boolean).length, [essay]);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      setAnalysis(await analyzeEssay({ task_type: taskType, prompt, essay }));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen">
      <header className="border-b border-ink/10 bg-white">
        <div className="mx-auto flex max-w-7xl flex-col gap-4 px-4 py-5 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <div className="flex items-center gap-2 text-sm font-semibold text-coral">
              <BookOpenCheck size={18} />
              IELTS Writing Studio
            </div>
            <h1 className="mt-1 text-2xl font-bold tracking-normal text-ink">Essay Checker</h1>
          </div>
          <div className="grid grid-cols-3 gap-2 text-center text-xs sm:min-w-80">
            <div className="rounded-md bg-mint px-3 py-2">
              <div className="font-bold text-ink">RAG</div>
              <div className="text-moss">criteria aware</div>
            </div>
            <div className="rounded-md bg-white px-3 py-2 ring-1 ring-ink/10">
              <div className="font-bold text-ink">Async</div>
              <div className="text-moss">parallel agents</div>
            </div>
            <div className="rounded-md bg-white px-3 py-2 ring-1 ring-ink/10">
              <div className="font-bold text-ink">2-5s</div>
              <div className="text-moss">target</div>
            </div>
          </div>
        </div>
      </header>

      <div className="mx-auto grid max-w-7xl gap-5 px-4 py-5 lg:grid-cols-[minmax(360px,0.9fr)_minmax(520px,1.1fr)]">
        <Panel>
          <form onSubmit={onSubmit} className="space-y-4">
            <div className="grid gap-2">
              <Label>Essay type</Label>
              <Select.Root value={taskType} onValueChange={(value) => setTaskType(value as TaskType)}>
                <Select.Trigger className="flex h-10 w-full items-center justify-between rounded-md border border-ink/15 bg-white px-3 text-sm outline-none ring-coral/30 focus:ring-4">
                  <Select.Value />
                  <Select.Icon>
                    <ChevronDown size={16} />
                  </Select.Icon>
                </Select.Trigger>
                <Select.Portal>
                  <Select.Content className="overflow-hidden rounded-md border border-ink/10 bg-white shadow-panel">
                    <Select.Viewport>
                      {taskTypes.map((type) => (
                        <Select.Item key={type} value={type} className="flex cursor-pointer items-center gap-2 px-3 py-2 text-sm outline-none hover:bg-mint">
                          <Select.ItemText>{type}</Select.ItemText>
                        </Select.Item>
                      ))}
                    </Select.Viewport>
                  </Select.Content>
                </Select.Portal>
              </Select.Root>
            </div>

            <div className="grid gap-2">
              <Label htmlFor="prompt">Question prompt</Label>
              <Input id="prompt" value={prompt} onChange={(event) => setPrompt(event.target.value)} />
            </div>

            <div className="grid gap-2">
              <div className="flex items-center justify-between">
                <Label htmlFor="essay">Student essay</Label>
                <span className="text-xs font-semibold text-moss">{wordCount} words</span>
              </div>
              <textarea
                id="essay"
                value={essay}
                onChange={(event) => setEssay(event.target.value)}
                className="min-h-[420px] w-full resize-y rounded-md border border-ink/15 bg-white px-3 py-3 text-sm leading-6 outline-none ring-coral/30 transition focus:border-coral focus:ring-4"
              />
            </div>

            {error ? (
              <div className="flex gap-2 rounded-md border border-coral/30 bg-coral/10 p-3 text-sm text-ink">
                <AlertCircle className="mt-0.5 shrink-0" size={16} />
                <span>{error}</span>
              </div>
            ) : null}

            <Button type="submit" disabled={loading} className="w-full">
              {loading ? <Loader2 className="animate-spin" size={18} /> : <Sparkles size={18} />}
              {loading ? "Checking essay" : "Check essay"}
            </Button>
          </form>
        </Panel>

        <section className="space-y-5">
          {analysis ? <Results analysis={analysis} /> : <EmptyState />}
        </section>
      </div>
    </main>
  );
}

function EmptyState() {
  return (
    <Panel className="flex min-h-[560px] flex-col justify-center">
      <div className="mx-auto max-w-md text-center">
        <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-md bg-mint text-ink">
          <FileText size={28} />
        </div>
        <h2 className="mt-5 text-xl font-bold">Ready for a full writing report</h2>
        <p className="mt-2 text-sm leading-6 text-moss">
          Submit an essay to generate band scores, criterion feedback, inline error annotations, vocabulary notes, grammar patterns, and a revised version.
        </p>
      </div>
    </Panel>
  );
}

function Results({ analysis }: { analysis: EssayAnalysis }) {
  const scoreRows = [
    ["TR", analysis.scores.TR],
    ["CC", analysis.scores.CC],
    ["LR", analysis.scores.LR],
    ["GRA", analysis.scores.GRA]
  ] as const;

  return (
    <>
      <Panel>
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <div className="flex items-center gap-2 text-sm font-semibold text-coral">
              <BarChart3 size={18} />
              Estimated band
            </div>
            <div className="mt-2 text-6xl font-black text-ink">{analysis.scores.overall.toFixed(1)}</div>
          </div>
          <div className="flex items-center gap-2 rounded-md bg-cloud px-3 py-2 text-xs font-semibold text-moss">
            <Clock size={15} />
            {analysis.response_time_ms} ms · {analysis.model_used}
          </div>
        </div>
        <div className="mt-5 grid gap-3 sm:grid-cols-4">
          {scoreRows.map(([label, value]) => (
            <div key={label} className="rounded-md border border-ink/10 p-3">
              <div className="text-xs font-bold text-moss">{label}</div>
              <div className="mt-2 h-2 rounded-full bg-cloud">
                <div className="h-2 rounded-full bg-coral" style={{ width: `${(value / 9) * 100}%` }} />
              </div>
              <div className="mt-2 text-2xl font-bold">{value.toFixed(1)}</div>
            </div>
          ))}
        </div>
      </Panel>

      <Tabs.Root defaultValue="feedback" className="rounded-lg border border-ink/10 bg-white shadow-panel">
        <Tabs.List className="grid grid-cols-4 border-b border-ink/10 text-xs font-bold text-moss">
          {["feedback", "errors", "language", "rewrite"].map((tab) => (
            <Tabs.Trigger key={tab} value={tab} className="px-2 py-3 capitalize data-[state=active]:bg-mint data-[state=active]:text-ink">
              {tab}
            </Tabs.Trigger>
          ))}
        </Tabs.List>

        <Tabs.Content value="feedback" className="space-y-4 p-5">
          {Object.entries(analysis.feedback).map(([criterion, feedback]) => (
            <div key={criterion} className="rounded-md border border-ink/10 p-4">
              <h3 className="font-bold">{criterion}</h3>
              <FeedbackList title="Strengths" items={feedback.strengths} />
              <FeedbackList title="Weaknesses" items={feedback.weaknesses} />
              <FeedbackList title="How to improve" items={feedback.how_to_improve} />
            </div>
          ))}
          <div className="rounded-md bg-cloud p-4">
            <h3 className="font-bold">Personalized recommendations</h3>
            <div className="mt-3 space-y-2">
              {analysis.recommendations.map((item) => (
                <div key={item.title} className="flex gap-2 text-sm">
                  <Check className="mt-0.5 shrink-0 text-coral" size={16} />
                  <span>
                    <strong>{item.title}:</strong> {item.action}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </Tabs.Content>

        <Tabs.Content value="errors" className="space-y-3 p-5">
          {analysis.annotations.map((annotation, index) => (
            <div key={`${annotation.error}-${index}`} className="rounded-md border border-ink/10 p-4">
              <div className="flex flex-wrap items-center gap-2">
                <span className="rounded-md bg-coral/10 px-2 py-1 text-xs font-bold text-coral">{annotation.error}</span>
                <span className="text-xs font-semibold text-moss">{annotation.severity}</span>
              </div>
              <p className="mt-3 text-sm leading-6 text-ink">{annotation.sentence}</p>
              <p className="mt-2 text-sm text-moss">{annotation.explanation}</p>
              <p className="mt-2 text-sm font-semibold">Suggestion: {annotation.suggestion}</p>
            </div>
          ))}
        </Tabs.Content>

        <Tabs.Content value="language" className="grid gap-4 p-5 md:grid-cols-2">
          <LanguageBlock title="Vocabulary" items={[`Range: ${analysis.vocabulary.range_level}`, ...analysis.vocabulary.upgrade_suggestions, ...analysis.vocabulary.collocation_notes]} />
          <LanguageBlock title="Grammar" items={[`Accuracy: ${analysis.grammar.accuracy_level}`, ...analysis.grammar.recurring_errors, ...analysis.grammar.punctuation_notes]} />
          <LanguageBlock title="Strong words" items={analysis.vocabulary.strong_words.length ? analysis.vocabulary.strong_words : ["No standout long-form topic words detected yet."]} />
          <LanguageBlock title="Retrieved comparisons" items={analysis.comparisons.map((item) => item.text)} />
        </Tabs.Content>

        <Tabs.Content value="rewrite" className="p-5">
          <pre className="whitespace-pre-wrap rounded-md bg-cloud p-4 text-sm leading-6 text-ink">{analysis.improved_version}</pre>
        </Tabs.Content>
      </Tabs.Root>
    </>
  );
}

function FeedbackList({ title, items }: { title: string; items: string[] }) {
  return (
    <div className="mt-3">
      <div className="text-xs font-bold uppercase text-moss">{title}</div>
      <ul className="mt-1 space-y-1 text-sm leading-6">
        {items.map((item) => (
          <li key={item}>· {item}</li>
        ))}
      </ul>
    </div>
  );
}

function LanguageBlock({ title, items }: { title: string; items: string[] }) {
  return (
    <div className="rounded-md border border-ink/10 p-4">
      <h3 className="font-bold">{title}</h3>
      <ul className="mt-3 space-y-2 text-sm leading-6 text-moss">
        {items.map((item, index) => (
          <li key={`${title}-${index}`}>{item}</li>
        ))}
      </ul>
    </div>
  );
}
