import type { QueryClient } from "@tanstack/react-query"
import {
  createRootRouteWithContext,
  HeadContent,
  Outlet,
} from "@tanstack/react-router"

import { SiteHeader } from "@/components/SiteHeader"
import { PlayerProvider } from "@/features/player/PlayerProvider"

export const Route = createRootRouteWithContext<{
  queryClient: QueryClient
}>()({
  head: () => ({ meta: [{ title: "OP Laughs" }] }),
  component: RootLayout,
})

function RootLayout() {
  return (
    <PlayerProvider>
      <HeadContent />
      <SiteHeader />
      <main className="mx-auto flex max-w-3xl flex-col gap-6 px-4 py-6">
        <Outlet />
      </main>
    </PlayerProvider>
  )
}
