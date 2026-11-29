import type { Checkpoint } from '@/api/types'
import { RiskBadge } from '@/components/RiskBadge'
import { formatLocalTime } from '@/lib/format'

/** Content of the map popup for one checkpoint. */
export function CheckpointPopup({ checkpoint }: { checkpoint: Checkpoint }) {
  return (
    <div className="flex max-w-60 flex-col gap-1 text-xs text-black">
      <strong>
        Checkpoint {checkpoint.index} · mil {checkpoint.mile}
      </strong>
      <span>ETA: {formatLocalTime(checkpoint.eta)}</span>
      <span>
        Angin {checkpoint.weather.wind_mph} mph · Hujan {checkpoint.weather.rain_in_hr} in/jam · Salju{' '}
        {checkpoint.weather.snow_in_hr} in/jam
      </span>
      <RiskBadge level={checkpoint.risk.level} prefix="Risiko" variant="text" />
      {checkpoint.risk.reasons.length > 0 ? (
        <ul className="list-disc pl-4">
          {checkpoint.risk.reasons.map((reason) => (
            <li key={reason}>{reason}</li>
          ))}
        </ul>
      ) : (
        <span>Tidak ada risiko cuaca signifikan.</span>
      )}
    </div>
  )
}
