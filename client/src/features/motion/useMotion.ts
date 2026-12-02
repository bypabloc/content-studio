import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';

import { useApi } from '@/shared/api/context';
import type { components } from '@/shared/api/schema';

export type Job = components['schemas']['Job'];

/** Una composición de `GET /motion/compositions` (spec 051, AC-3). */
export interface Composition {
  id: string;
  theme: string;
  formats: string[];
  requires: string[];
  fps: number;
  duration_s: number;
  props: unknown;
}

export interface CompositionsOut {
  engine_ready: boolean;
  compositions: Composition[];
}

const RUNNING = ['queued', 'running'];

export function useCompositions() {
  const api = useApi();
  return useQuery({
    queryKey: ['motion', 'compositions'],
    queryFn: () => api.get<CompositionsOut>('/motion/compositions'),
  });
}

/** Encola un trabajo de motion y lo sigue hasta que termina; `job` es su último estado. */
export function useMotionJob(kind: 'motion.still' | 'motion.render') {
  const api = useApi();
  const queryClient = useQueryClient();
  const [jobId, setJobId] = useState<number | null>(null);
  const job = useQuery({
    queryKey: ['job', jobId],
    queryFn: () => api.get<Job>(`/jobs/${jobId}`),
    enabled: jobId !== null,
    refetchInterval: (query) => (query.state.data && RUNNING.includes(query.state.data.status) ? 1000 : false),
  });
  const enqueue = useMutation({
    mutationFn: (params: Record<string, unknown>) => api.post<Job>('/jobs', { kind, params }),
    onSuccess: (created) => {
      setJobId(created.id);
      void queryClient.invalidateQueries({ queryKey: ['jobs'] });
    },
  });
  const current = jobId === null ? undefined : job.data;
  return {
    job: current,
    start: enqueue.mutate,
    busy: enqueue.isPending || (current !== undefined && RUNNING.includes(current.status)),
    error: enqueue.error,
  };
}

/** Los cuadros de la vista previa: el primero, el del medio y 45 antes del final (diseño de la spec 051, §4.2). */
export function stillFrames(composition: Composition): number[] {
  const total = Math.max(1, Math.round(composition.duration_s * composition.fps));
  return [...new Set([0, Math.floor(total / 2), Math.max(0, total - 45)])];
}
