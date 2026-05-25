type Props = {
  value: number;
};

export function ConfidenceBar({ value }: Props) {
  const pct = Math.round(value * 100);
  const color = value >= 0.75 ? "bg-teal" : value >= 0.5 ? "bg-amber-500" : "bg-coral";

  return (
    <div className="w-full">
      <div className="mb-1 flex items-center justify-between text-xs text-slate-600">
        <span>Confidence</span>
        <span>{pct}%</span>
      </div>
      <div className="h-2 w-full overflow-hidden rounded bg-slate-200">
        <div className={`h-full ${color}`} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
