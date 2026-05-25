import type { InsightDetail } from "../api/client";

type Props = {
  detail: InsightDetail;
};

export function TeamsPreviewCard({ detail }: Props) {
  const summary = detail.insight.edited_summary || detail.insight.summary;

  return (
    <section className="rounded border border-line bg-white p-4">
      <div className="mb-2 text-sm font-semibold text-slate-700">Teams Preview</div>
      <div className="space-y-2 text-sm">
        <div className="font-semibold">{detail.article?.title}</div>
        <p className="text-slate-700">{summary}</p>
        <p className="text-slate-600">{detail.insight.business_impact}</p>
        {detail.article?.url ? (
          <a className="text-teal underline" href={detail.article.url} target="_blank" rel="noreferrer">
            Source
          </a>
        ) : null}
      </div>
    </section>
  );
}
