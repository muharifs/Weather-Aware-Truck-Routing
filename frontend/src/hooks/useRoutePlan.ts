import { useMutation } from '@tanstack/react-query'
import { useState } from 'react'
import { PlanError, planRoutes } from '@/api/client'
import type { PlanRequest, PlanResponse } from '@/api/types'

/** Request a route plan and keep track of which of its routes is selected. */
export function useRoutePlan() {
  const [selectedId, setSelectedId] = useState<string | null>(null)

  const mutation = useMutation<PlanResponse, PlanError, PlanRequest>({
    mutationFn: planRoutes,
    onSuccess: (plan) => setSelectedId(plan.recommended_route_id),
  })

  return {
    planRoute: (request: PlanRequest) => mutation.mutate(request),
    plan: mutation.data ?? null,
    error: mutation.error,
    isPending: mutation.isPending,
    selectedId,
    selectRoute: setSelectedId,
  }
}
