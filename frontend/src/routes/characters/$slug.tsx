import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, Link, notFound } from "@tanstack/react-router"

import { ApiError } from "@/api/client"
import { characterQuery } from "@/api/queries/characters"
import { laughsQuery } from "@/api/queries/laughs"
import { EmptyState } from "@/components/EmptyState"
import { buttonVariants } from "@/components/ui/button"
import { CharacterAvatar } from "@/features/characters/CharacterAvatar"
import { LaughList } from "@/features/laughs/LaughList"

export const Route = createFileRoute("/characters/$slug")({
  loader: async ({ context: { queryClient }, params: { slug } }) => {
    try {
      const [character] = await Promise.all([
        queryClient.ensureQueryData(characterQuery(slug)),
        queryClient.ensureQueryData(laughsQuery({ characterSlug: slug })),
      ])
      return { name: character.name }
    } catch (error) {
      if (error instanceof ApiError && error.status === 404) throw notFound()
      throw error
    }
  },
  head: ({ loaderData }) => ({
    meta: loaderData ? [{ title: `${loaderData.name} | OP Laughs` }] : [],
  }),
  notFoundComponent: CharacterNotFound,
  component: CharacterPage,
})

function CharacterPage() {
  const { slug } = Route.useParams()
  const { data: character } = useSuspenseQuery(characterQuery(slug))
  const { data: laughs } = useSuspenseQuery(
    laughsQuery({ characterSlug: slug })
  )
  return (
    <>
      <div className="flex items-center gap-4">
        <CharacterAvatar character={character} />
        <div>
          <h1 className="font-heading text-2xl font-medium">
            {character.name}
          </h1>
          {character.epithet && (
            <p className="text-muted-foreground">{character.epithet}</p>
          )}
        </div>
      </div>
      {laughs.length > 0 ? (
        <LaughList laughs={laughs} showCharacter={false} />
      ) : (
        <EmptyState
          title="No laughs yet"
          description={`No laughs have been added for ${character.name}.`}
        />
      )}
    </>
  )
}

function CharacterNotFound() {
  return (
    <EmptyState
      title="Character not found"
      description="This character isn’t in the catalog."
    >
      <Link to="/characters" className={buttonVariants({ variant: "outline" })}>
        All characters
      </Link>
    </EmptyState>
  )
}
