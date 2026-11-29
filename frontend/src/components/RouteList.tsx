import type { PlanResponse } from '@/api/types'
import { RouteCard } from '@/components/RouteCard'

type Props = {
  plan: PlanResponse
  selectedId: string
  onSelect: (id: string) => void
}

export function RouteList({ plan, selectedId, onSelect }: Props) {
  return (
    <div className="flex flex-col gap-2">
      <p className="rounded-lg bg-muted p-2 text-sm">
        <strong>Rekomendasi:</strong> {plan.recommendation_reason}
      </p>
      {plan.routes.map((route) => (
        <RouteCard
          key={route.id}
          route={route}
          recommended={route.id === plan.recommended_route_id}
          selected={route.id === selectedId}
          onSelect={onSelect}
        />
      ))}
    </div>
  )
}
