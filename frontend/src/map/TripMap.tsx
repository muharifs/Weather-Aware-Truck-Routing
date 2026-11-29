import { useEffect, useMemo, useRef, useState } from 'react'
import Map, { Marker, Popup, type MapRef } from 'react-map-gl/maplibre'
import type { Checkpoint, PlanResponse } from '@/api/types'
import { CheckpointPopup } from '@/components/CheckpointPopup'
import { decodePolyline } from '@/lib/format'
import { RISK_COLORS, RISK_LABELS } from '@/lib/risk'
import { RouteLayers } from '@/map/RouteLayers'

type Props = {
  plan: PlanResponse | null
  selectedId: string | null
  onSelect: (id: string) => void
}

export function TripMap({ plan, selectedId, onSelect }: Props) {
  const mapRef = useRef<MapRef>(null)
  // The popup belongs to one plan; it disappears automatically when a new plan arrives.
  const [popup, setPopup] = useState<{ plan: PlanResponse | null; checkpoint: Checkpoint } | null>(null)
  const openCheckpoint = popup && popup.plan === plan ? popup.checkpoint : null
  const setOpenCheckpoint = (checkpoint: Checkpoint | null) => setPopup(checkpoint ? { plan, checkpoint } : null)

  const lines = useMemo(
    () => (plan ? plan.routes.map((route) => ({ id: route.id, coordinates: decodePolyline(route.geometry) })) : []),
    [plan],
  )

  // Fit the map to every route whenever a new plan arrives.
  useEffect(() => {
    const all = lines.flatMap((line) => line.coordinates)
    if (all.length === 0) return
    const lngs = all.map((c) => c[0])
    const lats = all.map((c) => c[1])
    mapRef.current?.fitBounds(
      [[Math.min(...lngs), Math.min(...lats)], [Math.max(...lngs), Math.max(...lats)]],
      { padding: 60, duration: 800 },
    )
  }, [lines])

  const selected = plan?.routes.find((route) => route.id === selectedId)

  return (
    <Map
      ref={mapRef}
      initialViewState={{ longitude: -98, latitude: 38, zoom: 3.5 }}
      mapStyle="https://demotiles.maplibre.org/style.json"
      style={{ width: '100%', height: '100%' }}
      interactiveLayerIds={lines.map((line) => `line-${line.id}`)}
      onClick={(event) => {
        const hit = event.features?.[0]?.layer.id
        if (hit?.startsWith('line-')) onSelect(hit.replace('line-', ''))
      }}
    >
      <RouteLayers lines={lines} selectedId={selectedId} recommendedId={plan?.recommended_route_id} />

      {selected?.checkpoints.map((checkpoint) => (
        <Marker
          key={checkpoint.index}
          longitude={checkpoint.lng}
          latitude={checkpoint.lat}
          anchor="center"
          onClick={(event) => {
            event.originalEvent.stopPropagation()
            setOpenCheckpoint(checkpoint)
          }}
        >
          <button
            type="button"
            aria-label={`Checkpoint ${checkpoint.index}, mil ${checkpoint.mile}, risiko ${RISK_LABELS[checkpoint.risk.level]}`}
            className="size-4 cursor-pointer rounded-full border-2 border-white shadow"
            style={{ backgroundColor: RISK_COLORS[checkpoint.risk.level] }}
          />
        </Marker>
      ))}

      {openCheckpoint && (
        <Popup
          longitude={openCheckpoint.lng}
          latitude={openCheckpoint.lat}
          anchor="bottom"
          offset={12}
          closeOnClick={false}
          onClose={() => setOpenCheckpoint(null)}
        >
          <CheckpointPopup checkpoint={openCheckpoint} />
        </Popup>
      )}
    </Map>
  )
}
