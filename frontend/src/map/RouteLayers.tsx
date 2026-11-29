import { Layer, Source } from 'react-map-gl/maplibre'

export type RouteLine = { id: string; coordinates: [number, number][] }

type Props = {
  lines: RouteLine[]
  selectedId: string | null
  recommendedId: string | undefined
}

/** One line layer per route (layer id: line-<route id>). */
export function RouteLayers({ lines, selectedId, recommendedId }: Props) {
  return lines.map((line) => {
    const isSelected = line.id === selectedId
    const isRecommended = line.id === recommendedId
    return (
      <Source
        key={line.id}
        id={line.id}
        type="geojson"
        data={{ type: 'Feature', properties: {}, geometry: { type: 'LineString', coordinates: line.coordinates } }}
      >
        <Layer
          id={`line-${line.id}`}
          type="line"
          layout={{ 'line-cap': 'round', 'line-join': 'round' }}
          paint={{
            'line-color': isRecommended ? '#2563eb' : '#64748b',
            'line-width': isSelected ? 7 : isRecommended ? 5 : 3,
            'line-opacity': isSelected || isRecommended ? 0.95 : 0.6,
          }}
        />
      </Source>
    )
  })
}
