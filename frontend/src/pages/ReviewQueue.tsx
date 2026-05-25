import type { Insight } from "../api/client";
import { usePendingInsights } from "../api/client";
import { ConfidenceBar } from "../components/ConfidenceBar";
import { RiskFlagBadge } from "../components/RiskFlagBadge";

type Props = {
  selectedId: number | null;
  onSelect: (id: number) => void;
};

export function ReviewQueue({ selectedId, onSelect }: Props) {
  const { data, isLoading } = usePendingInsights();

  if (isLoading) {
    return <div className="rounded border border-line bg-white p-4 text-sm text-slate-500">Loading</div>;
  }

  const insights = data ?? [];

  return (
    <section className="rounded border border-line bg-white">
      <div className="border-b border-line px-4 py-3">
        <h2 className="text-base font-semibold">Review Queue</h2>
      </div>
      <div className="divide-y divide-line">
        {insights.length ? (
          insights.map((insight) => (
            <QueueItem
              key={insight.id}
              insight={insight}
              selected={selectedId === insight.id}
              onSelect={() => insight.id && onSelect(insight.id)}
            />
          ))
        ) : (
          <div className="p-4 text-sm text-slate-500">No pending insights</div>
        )}
      </div>
    </section>
  );
}

function QueueItem({ insight, selected, onSelect }: { insight: Insight; selected: boolean; onSelect: () => void }) {
  return (
    <button
      className={`block w-full px-4 py-3 text-left transition ${
        selected ? "bg-teal/10" : "bg-white hover:bg-slate-50"
      }`}
      onClick={onSelect}
    >
      <div className="mb-3 flex items-start justify-between gap-3">
        <div className="min-w-0">
          <div className="truncate text-sm font-semibold">{insight.summary}</div>
          <div className="mt-1 text-xs text-slate-500">Run #{insight.run_id ?? "-"}</div>
        </div>
        <span className="rounded bg-slate-100 px-2 py-1 text-xs text-slate-700">{insight.status}</span>
      </div>
      <div className="grid gap-3 sm:grid-cols-[1fr_160px]">
        <div className="flex flex-wrap gap-2">
          {insight.risk_flags.map((flag) => (
            <RiskFlagBadge key={flag} flag={flag} />
          ))}
        </div>
        <ConfidenceBar value={insight.confidence_score} />
      </div>
    </button>
  );
}
