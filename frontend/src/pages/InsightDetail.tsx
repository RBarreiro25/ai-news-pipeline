import { Check, Pencil, RefreshCw, X } from "lucide-react";
import { useEffect, useState } from "react";
import { useApproveInsight, useEditInsight, useInsight, useRejectInsight, useReprocessInsight } from "../api/client";
import { ObservabilityPanel } from "../components/ObservabilityPanel";
import { TeamsPreviewCard } from "../components/TeamsPreviewCard";

type Props = {
  insightId: number | null;
};

export function InsightDetail({ insightId }: Props) {
  const { data, isLoading } = useInsight(insightId);
  const approve = useApproveInsight();
  const reject = useRejectInsight();
  const edit = useEditInsight();
  const reprocess = useReprocessInsight();
  const [summary, setSummary] = useState("");

  useEffect(() => {
    setSummary(data?.insight.edited_summary || data?.insight.summary || "");
  }, [data]);

  if (!insightId) {
    return <section className="rounded border border-line bg-white p-4 text-sm text-slate-500">Select an insight</section>;
  }

  if (isLoading || !data) {
    return <section className="rounded border border-line bg-white p-4 text-sm text-slate-500">Loading</section>;
  }

  const id = data.insight.id;

  return (
    <section className="grid gap-4 xl:grid-cols-[minmax(0,1fr)_320px]">
      <div className="rounded border border-line bg-white">
        <div className="border-b border-line px-4 py-3">
          <h2 className="text-base font-semibold">{data.article?.title ?? "Insight"}</h2>
          <div className="mt-1 text-xs text-slate-500">{data.article?.source}</div>
        </div>
        <div className="space-y-4 p-4">
          <label className="block">
            <span className="mb-2 block text-sm font-medium">Summary</span>
            <textarea
              className="min-h-32 w-full resize-y rounded border border-line px-3 py-2 text-sm outline-none focus:border-teal"
              value={summary}
              onChange={(event) => setSummary(event.target.value)}
            />
          </label>
          <div>
            <div className="mb-2 text-sm font-medium">Business Impact</div>
            <p className="text-sm leading-6 text-slate-700">{data.insight.business_impact}</p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              className="inline-flex items-center gap-2 rounded bg-teal px-3 py-2 text-sm font-semibold text-white disabled:opacity-60"
              disabled={!id || approve.isPending}
              onClick={() => id && approve.mutate({ id, reviewer: "demo-reviewer" })}
              title="Approve"
            >
              <Check size={16} />
              Approve
            </button>
            <button
              className="inline-flex items-center gap-2 rounded border border-line bg-white px-3 py-2 text-sm font-semibold text-ink disabled:opacity-60"
              disabled={!id || edit.isPending || !summary.trim()}
              onClick={() => id && edit.mutate({ id, edited_summary: summary, reviewer: "demo-reviewer" })}
              title="Save Edit"
            >
              <Pencil size={16} />
              Save
            </button>
            <button
              className="inline-flex items-center gap-2 rounded border border-orange-200 bg-orange-50 px-3 py-2 text-sm font-semibold text-orange-800 disabled:opacity-60"
              disabled={!id || reject.isPending}
              onClick={() => id && reject.mutate({ id, reviewer: "demo-reviewer" })}
              title="Reject"
            >
              <X size={16} />
              Reject
            </button>
            <button
              className="inline-flex items-center gap-2 rounded border border-line bg-white px-3 py-2 text-sm font-semibold text-ink disabled:opacity-60"
              disabled={!id || reprocess.isPending}
              onClick={() => id && reprocess.mutate(id)}
              title="Reprocess"
            >
              <RefreshCw size={16} />
              Reprocess
            </button>
          </div>
        </div>
      </div>
      <div className="space-y-4">
        <ObservabilityPanel insight={data.insight} />
        <TeamsPreviewCard detail={data} />
      </div>
    </section>
  );
}
