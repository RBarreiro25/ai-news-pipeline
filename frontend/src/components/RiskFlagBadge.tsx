type Props = {
  flag: string;
};

export function RiskFlagBadge({ flag }: Props) {
  const isHigh = flag.includes("prompt") || flag.includes("unknown");
  return (
    <span
      className={`inline-flex items-center rounded px-2 py-1 text-xs font-medium ${
        isHigh ? "bg-orange-100 text-orange-800" : "bg-slate-200 text-slate-700"
      }`}
    >
      {flag.split("_").join(" ")}
    </span>
  );
}
