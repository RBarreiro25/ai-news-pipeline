import { FileText, ListChecks, Play, RotateCw, ShieldAlert } from "lucide-react";
import { useState } from "react";
import { useRunPipeline, useRunPromptInjectionDemo } from "./api/client";
import { InsightDetail } from "./pages/InsightDetail";
import { PipelineLogs } from "./pages/PipelineLogs";
import { ReviewQueue } from "./pages/ReviewQueue";

type View = "review" | "logs";

export default function App() {
  const [view, setView] = useState<View>("review");
  const [selectedInsightId, setSelectedInsightId] = useState<number | null>(null);
  const runPipeline = useRunPipeline();
  const runDemo = useRunPromptInjectionDemo();

  return (
    <div className="min-h-screen">
      <header className="border-b border-line bg-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-3">
          <div>
            <h1 className="text-lg font-semibold">Enterprise AI News Pipeline</h1>
            <div className="text-xs text-slate-500">Governed intelligence review</div>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <button
              className={`inline-flex items-center gap-2 rounded px-3 py-2 text-sm font-medium ${
                view === "review" ? "bg-ink text-white" : "bg-slate-100 text-ink"
              }`}
              onClick={() => setView("review")}
            >
              <ListChecks size={16} />
              Review
            </button>
            <button
              className={`inline-flex items-center gap-2 rounded px-3 py-2 text-sm font-medium ${
                view === "logs" ? "bg-ink text-white" : "bg-slate-100 text-ink"
              }`}
              onClick={() => setView("logs")}
            >
              <FileText size={16} />
              Logs
            </button>
            <button
              className="inline-flex items-center gap-2 rounded bg-teal px-3 py-2 text-sm font-semibold text-white disabled:opacity-60"
              disabled={runPipeline.isPending}
              onClick={() => runPipeline.mutate()}
            >
              {runPipeline.isPending ? <RotateCw className="animate-spin" size={16} /> : <Play size={16} />}
              Run
            </button>
            <button
              className="inline-flex items-center gap-2 rounded border border-orange-200 bg-orange-50 px-3 py-2 text-sm font-semibold text-orange-800 disabled:opacity-60"
              disabled={runDemo.isPending}
              onClick={() => runDemo.mutate()}
            >
              {runDemo.isPending ? <RotateCw className="animate-spin" size={16} /> : <ShieldAlert size={16} />}
              Demo
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-4 py-5">
        {view === "review" ? (
          <div className="grid gap-4 lg:grid-cols-[390px_minmax(0,1fr)]">
            <ReviewQueue selectedId={selectedInsightId} onSelect={setSelectedInsightId} />
            <InsightDetail insightId={selectedInsightId} />
          </div>
        ) : (
          <PipelineLogs />
        )}
      </main>
    </div>
  );
}
