import type { RiskLevel } from '@/api/types'

export const RISK_COLORS: Record<RiskLevel, string> = {
  LOW: '#16a34a',
  MODERATE: '#ca8a04',
  HIGH: '#ea580c',
  SEVERE: '#dc2626',
  NO_TRAVEL: '#450a0a',
}

export const RISK_LABELS: Record<RiskLevel, string> = {
  LOW: 'Rendah',
  MODERATE: 'Sedang',
  HIGH: 'Tinggi',
  SEVERE: 'Parah',
  NO_TRAVEL: 'Dilarang jalan',
}
