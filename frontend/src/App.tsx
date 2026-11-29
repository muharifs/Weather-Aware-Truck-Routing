import { ERROR_MESSAGES } from '@/api/client'
import { RouteList } from '@/components/RouteList'
import { TripForm } from '@/components/TripForm'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { useRoutePlan } from '@/hooks/useRoutePlan'
import { TripMap } from '@/map/TripMap'

export default function App() {
  const { planRoute, plan, error, isPending, selectedId, selectRoute } = useRoutePlan()
  const serverErrors = error?.code === 'VALIDATION_ERROR' ? error.details : {}

  return (
    <div className="flex h-screen w-screen flex-col md:flex-row">
      <aside className="flex max-h-[55vh] w-full shrink-0 flex-col gap-4 overflow-y-auto border-b p-4 md:max-h-none md:w-96 md:border-r md:border-b-0">
        <h1 className="text-lg font-semibold">Weather-Aware Truck Routing</h1>
        <TripForm onSubmit={planRoute} isPending={isPending} serverErrors={serverErrors} />
        {error && (
          <Alert variant="destructive">
            <AlertTitle>Rute gagal dibuat</AlertTitle>
            <AlertDescription>{ERROR_MESSAGES[error.code] ?? error.message}</AlertDescription>
          </Alert>
        )}
        {plan && selectedId && <RouteList plan={plan} selectedId={selectedId} onSelect={selectRoute} />}
      </aside>
      <main className="min-h-0 flex-1">
        <TripMap plan={plan} selectedId={selectedId} onSelect={selectRoute} />
      </main>
    </div>
  )
}
