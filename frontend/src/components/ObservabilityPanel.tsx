import type { Insight } from "../api/client";
import { ConfidenceBar } from "./ConfidenceBar";
import { RiskFlagBadge } from "./RiskFlagBadge";

type Props = {
  insight: Insight;
};

export function ObservabilityPanel({ insight }: Props) {
  return (
    <aside className="space-y-4 rounded border border-line bg-white p-4">
      <div>
        <div className="text-xs uppercase text-slate-500">Status</div>
        <div className="mt-1 font-semibold">{insight.status}</div>
      </div>
      <ConfidenceBar value={insight.confidence_score} />
      <div>
        <div className="text-xs uppercase text-slate-500">Relevance</div>
        <div className="mt-1 font-semibold">{Math.round(insight.relevance_score * 100)}%</div>
      </div>
      <div>
        <div className="mb-2 text-xs uppercase text-slate-500">Risk Flags</div>
        <div className="flex flex-wrap gap-2">
          {insight.risk_flags.length ? (
            insight.risk_flags.map((flag) => <RiskFlagBadge key={flag} flag={flag} />)
          ) : (
            <span className="text-sm text-slate-500">None</span>
          )}
        </div>
      </div>
      {insight.teams_message_payload ? (
        <div>
          <div className="text-xs uppercase text-slate-500">Delivery</div>
          <div className="mt-1 text-sm text-teal">Mock payload stored</div>
        </div>
      ) : null}
    </aside>
  );
}
