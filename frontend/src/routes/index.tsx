import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, Link } from "@tanstack/react-router"

import { laughsQuery } from "@/api/queries/laughs"
import { EmptyState } from "@/components/EmptyState"
import { buttonVariants } from "@/components/ui/button"
import { LaughList } from "@/features/laughs/LaughList"
import { LaughSearch } from "@/features/laughs/LaughSearch"

export const Route = createFileRoute("/")({
  // The router parses ?q=100 as a number.
  validateSearch: ({ q }: Record<string, unknown>): { q?: string } =>
    ["string", "number", "boolean"].includes(typeof q) && q !== ""
      ? { q: String(q) }
      : {},
  loaderDeps: ({ search: { q } }) => ({ q }),
  loader: ({ context: { queryClient }, deps: { q } }) =>
    queryClient.ensureQueryData(laughsQuery({ q })),
  component: LaughsPage,
})

function LaughsPage() {
  const { q } = Route.useSearch()
  const { data: laughs } = useSuspenseQuery(laughsQuery({ q }))
  return (
    <>
      <h1 className="font-heading text-2xl font-medium">Laughs</h1>
      <LaughSearch q={q ?? ""} />
      {laughs.length > 0 ? (
        <LaughList laughs={laughs} />
      ) : q === undefined ? (
        <EmptyState
          title="No laughs yet"
          description="Laughs will show up here once they are added."
        />
      ) : (
        <EmptyState
          title="No matches"
          description={`No laugh or character matches “${q}”.`}
        >
          <Link to="/" className={buttonVariants({ variant: "outline" })}>
            Clear search
          </Link>
        </EmptyState>
      )}
    </>
  )
}
