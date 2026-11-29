import type { RiskLevel } from '@/api/types'
import { Badge } from '@/components/ui/badge'
import { RISK_COLORS, RISK_LABELS } from '@/lib/risk'

type Props = {
  level: RiskLevel
  prefix: string
  variant?: 'badge' | 'text'
}

export function RiskBadge({ level, prefix, variant = 'badge' }: Props) {
  const label = `${prefix}: ${RISK_LABELS[level]}`
  if (variant === 'text') {
    return (
      <span style={{ color: RISK_COLORS[level] }} className="font-semibold">
        {label}
      </span>
    )
  }
  return (
    <Badge variant="outline" style={{ borderColor: RISK_COLORS[level], color: RISK_COLORS[level] }}>
      {label}
    </Badge>
  )
}
