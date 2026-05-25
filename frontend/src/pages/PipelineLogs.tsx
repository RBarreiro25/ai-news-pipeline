import { Clock } from "lucide-react";
import { usePipelineLogs } from "../api/client";

export function PipelineLogs() {
  const { data, isLoading } = usePipelineLogs();

  if (isLoading) {
    return <section className="rounded border border-line bg-white p-4 text-sm text-slate-500">Loading</section>;
  }

  const logs = data ?? [];

  return (
    <section className="rounded border border-line bg-white">
      <div className="border-b border-line px-4 py-3">
        <h2 className="text-base font-semibold">Pipeline Logs</h2>
      </div>
      <div className="divide-y divide-line">
        {logs.length ? (
          logs.map((log) => (
            <div key={log.id} className="grid gap-3 px-4 py-3 md:grid-cols-[180px_1fr_120px]">
              <div className="flex items-center gap-2 text-sm font-medium">
                <Clock size={16} />
                {log.stage}
              </div>
              <div className="min-w-0 text-sm text-slate-600">
                <span className="font-medium text-ink">{log.status}</span>
                {log.message ? <span> | {log.message}</span> : null}
                <div className="mt-1 text-xs text-slate-500">
                  run #{log.run_id} | in {log.tokens_in} | out {log.tokens_out} | ${log.est_cost_usd.toFixed(4)}
                </div>
              </div>
              <div className="text-sm text-slate-600">{log.latency_ms} ms</div>
            </div>
          ))
        ) : (
          <div className="p-4 text-sm text-slate-500">No logs</div>
        )}
      </div>
    </section>
  );
}
