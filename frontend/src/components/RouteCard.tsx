import type { Route } from '@/api/types'
import { RiskBadge } from '@/components/RiskBadge'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent } from '@/components/ui/card'
import { formatDuration, formatLocalTime } from '@/lib/format'
import { cn } from '@/lib/utils'

type Props = {
  route: Route
  recommended: boolean
  selected: boolean
  onSelect: (id: string) => void
}

export function RouteCard({ route, recommended, selected, onSelect }: Props) {
  const { summary } = route
  return (
    <button type="button" onClick={() => onSelect(route.id)} aria-pressed={selected} className="text-left">
      <Card className={cn('transition-colors', selected && 'ring-2 ring-primary')}>
        <CardContent className="flex flex-col gap-1 text-sm">
          <div className="flex items-center justify-between">
            <span className="font-medium">{route.id.replace('route_', 'Rute ')}</span>
            <span className="flex gap-1">
              {recommended && <Badge>Direkomendasikan</Badge>}
              <RiskBadge level={summary.max_risk_level} prefix="Maks" />
            </span>
          </div>
          <div>{route.distance_mi} mil · {formatDuration(route.duration_min)}</div>
          <div>Tiba: {formatLocalTime(route.arrival_time)}</div>
          <div className="text-muted-foreground">
            Parah {summary.severe_miles} mil · Tinggi {summary.high_miles} mil · Rata-rata risiko {summary.avg_risk_score}
          </div>
          {summary.has_no_travel && <div className="font-medium text-destructive">Ada titik dengan status dilarang jalan</div>}
        </CardContent>
      </Card>
    </button>
  )
}
