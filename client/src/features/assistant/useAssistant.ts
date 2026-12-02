import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';

import { useApi } from '@/shared/api/context';
import type { components } from '@/shared/api/schema';

type Job = components['schemas']['Job'];
export type LlmStatus = components['schemas']['LlmStatus'];
export type LlmProvider = components['schemas']['LlmProvider'];

/** Los grupos de tareas que eligen su proveedor (spec 042, D-8). */
export const TASK_GROUPS = ['script', 'music', 'subtitles', 'publish', 'general'] as const;
export type TaskGroup = (typeof TASK_GROUPS)[number];
export const LOCAL = 'local';

const FINISHED = ['done', 'error', 'cancelled'];

/** El estado del asistente (spec 021, D-5). Mientras hay un modelo caliente se refresca, para la cuenta regresiva. */
export function useAssistantStatus() {
  const api = useApi();
  return useQuery({
    queryKey: ['llm', 'status'],
    queryFn: () => api.get<LlmStatus>('/llm/status'),
    refetchInterval: (query) => (query.state.data?.loaded ? 5000 : false),
  });
}

/** ¿Están el runtime y el modelo elegido en disco? Sin ellos, los botones llevan a Motores. */
export function assistantReady(status: LlmStatus | undefined): boolean {
  return Boolean(status?.runtime_installed && status.models.some((model) => model.model === status.selected && model.installed));
}

/** El estado de los proveedores (spec 043, D-1): no se refresca solo, porque cada consulta lanza los CLIs. */
export function useProviders(enabled = true) {
  const api = useApi();
  return useQuery({
    queryKey: ['llm', 'providers'],
    queryFn: () => api.get<LlmProvider[]>('/llm/providers'),
    select: (found: unknown) => (Array.isArray(found) ? (found as LlmProvider[]) : []),
    enabled,
    staleTime: 60_000,
  });
}

/** «Volver a comprobar»: pide el estado con `refresh=true` y reemplaza la caché. */
export function useRefreshProviders() {
  const api = useApi();
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () => api.get<LlmProvider[]>('/llm/providers?refresh=true'),
    onSuccess: (found) => queryClient.setQueryData(['llm', 'providers'], found),
  });
}

/** Un proveedor de suscripción está listo si su programa está y no dijo que falte la sesión (spec 043, D-4). */
export function providerReady(provider: LlmProvider | undefined): boolean {
  return Boolean(provider?.installed && provider.logged_in !== false);
}

/**
 * Una tarea del asistente (`llm.<tarea>`): la encola, sigue su trabajo en la caché de la cola (que actualizan los eventos)
 * y, cuando termina, pide su propuesta. Nada se aplica aquí: lo decide la pantalla con lo que el usuario acepta.
 */
export function useAssistantTask<R>(kind: string) {
  const api = useApi();
  const queryClient = useQueryClient();
  const [jobId, setJobId] = useState<number | null>(null);
  const start = useMutation({
    mutationFn: (params: Record<string, unknown>) => api.post<Job>('/jobs', { kind, params }),
    onSuccess: (job) => {
      setJobId(job.id);
      void queryClient.invalidateQueries({ queryKey: ['jobs'] });
    },
  });
  const jobs = useQuery({ queryKey: ['jobs'], queryFn: () => api.get<Job[]>('/jobs'), enabled: jobId !== null });
  const job = jobs.data?.find((item) => item.id === jobId);
  const result = useQuery({
    queryKey: ['llm', 'result', jobId],
    queryFn: () => api.get<R>(`/llm/jobs/${jobId}/result`),
    enabled: job?.status === 'done',
  });
  const busy = start.isPending || (jobId !== null && !FINISHED.includes(job?.status ?? 'queued'));
  return {
    run: (params: Record<string, unknown>) => {
      setJobId(null);
      start.mutate(params);
    },
    busy,
    jobId,
    error: job?.status === 'error' ? (job.error_code ?? 'process_failed') : start.error ? 'process_failed' : null,
    result: job?.status === 'done' ? result.data : undefined,
    reset: () => setJobId(null),
  };
}
