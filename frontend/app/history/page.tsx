import Link from "next/link";
import { ArrowLeft, Clock3 } from "lucide-react";

import { getHistory } from "@/lib/api";
import { Panel } from "@/components/ui";

export default async function HistoryPage() {
  const items = await getHistory();

  return (
    <main className="min-h-screen bg-cloud px-4 py-6">
      <div className="mx-auto max-w-5xl">
        <Link href="/" className="inline-flex items-center gap-2 text-sm font-semibold text-moss hover:text-ink">
          <ArrowLeft size={16} />
          Back to checker
        </Link>
        <div className="mt-5 flex items-end justify-between gap-4">
          <div>
            <p className="text-sm font-semibold text-coral">Teacher dashboard</p>
            <h1 className="text-3xl font-black text-ink">Feedback history</h1>
          </div>
          <div className="text-sm font-semibold text-moss">{items.length} essays</div>
        </div>

        <div className="mt-5 space-y-3">
          {items.map((item) => (
            <Panel key={item.id} className="shadow-none">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                <div>
                  <div className="flex flex-wrap items-center gap-2 text-xs font-bold text-moss">
                    <span>{item.task_type}</span>
                    <span className="inline-flex items-center gap-1">
                      <Clock3 size={13} />
                      {new Date(item.created_at).toLocaleString()}
                    </span>
                  </div>
                  <h2 className="mt-2 font-bold text-ink">{item.prompt}</h2>
                  <p className="mt-2 text-sm leading-6 text-moss">{item.essay_preview}</p>
                </div>
                <div className="rounded-md bg-mint px-4 py-3 text-center">
                  <div className="text-xs font-bold text-moss">Overall</div>
                  <div className="text-2xl font-black text-ink">{item.overall.toFixed(1)}</div>
                </div>
              </div>
            </Panel>
          ))}
          {!items.length ? <Panel>No essay history yet.</Panel> : null}
        </div>
      </div>
    </main>
  );
}
