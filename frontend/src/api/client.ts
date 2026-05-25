import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api"
});

export type Article = {
  id: number | null;
  source: string;
  url: string;
  title: string;
  content: string;
  lang: string;
  published_at: string | null;
  fetched_at: string | null;
  status: string;
};

export type Insight = {
  id: number | null;
  article_id: number;
  run_id: number | null;
  summary: string;
  business_impact: string;
  relevance_score: number;
  confidence_score: number;
  risk_flags: string[];
  status: string;
  edited_summary: string | null;
  reviewer: string | null;
  decided_at: string | null;
  teams_message_payload: Record<string, unknown> | null;
};

export type InsightDetail = {
  insight: Insight;
  article: Article | null;
};

export type PipelineLog = {
  id: number;
  run_id: number;
  article_id: number | null;
  stage: string;
  status: string;
  latency_ms: number;
  tokens_in: number;
  tokens_out: number;
  est_cost_usd: number;
  message: string | null;
  created_at: string;
};

export type PipelineRunResult = {
  run_id: number;
  fetched: number;
  processed: number;
  stopped: number;
  failed: number;
};

export function usePendingInsights() {
  return useQuery({
    queryKey: ["insights", "pending"],
    queryFn: async () => (await api.get<Insight[]>("/insights/pending")).data
  });
}

export function useInsight(id: number | null) {
  return useQuery({
    queryKey: ["insights", id],
    enabled: id !== null,
    queryFn: async () => (await api.get<InsightDetail>(`/insights/${id}`)).data
  });
}

export function usePipelineLogs() {
  return useQuery({
    queryKey: ["pipeline", "logs"],
    queryFn: async () => (await api.get<PipelineLog[]>("/pipeline/logs")).data
  });
}

export function useRunPipeline() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async () => (await api.post<PipelineRunResult>("/pipeline/run")).data,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["insights"] });
      void queryClient.invalidateQueries({ queryKey: ["pipeline"] });
    }
  });
}

export function useRunPromptInjectionDemo() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async () => (await api.post<PipelineRunResult>("/pipeline/run/prompt-injection-demo")).data,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["insights"] });
      void queryClient.invalidateQueries({ queryKey: ["pipeline"] });
    }
  });
}

export function useApproveInsight() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ id, reviewer }: { id: number; reviewer?: string }) =>
      (await api.post<Insight>(`/insights/${id}/approve`, { reviewer, publish: true })).data,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["insights"] });
      void queryClient.invalidateQueries({ queryKey: ["pipeline"] });
    }
  });
}

export function useRejectInsight() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ id, reviewer, notes }: { id: number; reviewer?: string; notes?: string }) =>
      (await api.post<Insight>(`/insights/${id}/reject`, { reviewer, notes })).data,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["insights"] });
    }
  });
}

export function useEditInsight() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ id, edited_summary, reviewer }: { id: number; edited_summary: string; reviewer?: string }) =>
      (await api.post<Insight>(`/insights/${id}/edit`, { edited_summary, reviewer })).data,
    onSuccess: (_, variables) => {
      void queryClient.invalidateQueries({ queryKey: ["insights"] });
      void queryClient.invalidateQueries({ queryKey: ["insights", variables.id] });
    }
  });
}

export function useReprocessInsight() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (id: number) => (await api.post<PipelineRunResult>(`/insights/${id}/reprocess`)).data,
    onSuccess: (_, id) => {
      void queryClient.invalidateQueries({ queryKey: ["insights"] });
      void queryClient.invalidateQueries({ queryKey: ["insights", id] });
      void queryClient.invalidateQueries({ queryKey: ["pipeline"] });
    }
  });
}
