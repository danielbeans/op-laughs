import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, Link } from "@tanstack/react-router"

import { charactersQuery } from "@/api/queries/characters"
import { EmptyState } from "@/components/EmptyState"
import {
  Item,
  ItemContent,
  ItemDescription,
  ItemGroup,
  ItemMedia,
  ItemTitle,
} from "@/components/ui/item"
import { CharacterAvatar } from "@/features/characters/CharacterAvatar"

export const Route = createFileRoute("/characters/")({
  loader: ({ context: { queryClient } }) =>
    queryClient.ensureQueryData(charactersQuery()),
  head: () => ({ meta: [{ title: "Characters | OP Laughs" }] }),
  component: CharactersPage,
})

function CharactersPage() {
  const { data: characters } = useSuspenseQuery(charactersQuery())
  return (
    <>
      <h1 className="font-heading text-2xl font-medium">Characters</h1>
      {characters.length > 0 ? (
        <ItemGroup>
          {characters.map((character) => (
            <div key={character.slug} role="listitem">
              <Item
                variant="outline"
                render={
                  <Link
                    to="/characters/$slug"
                    params={{ slug: character.slug }}
                  />
                }
              >
                <ItemMedia>
                  <CharacterAvatar character={character} />
                </ItemMedia>
                <ItemContent>
                  <ItemTitle>{character.name}</ItemTitle>
                  {character.epithet && (
                    <ItemDescription>{character.epithet}</ItemDescription>
                  )}
                </ItemContent>
              </Item>
            </div>
          ))}
        </ItemGroup>
      ) : (
        <EmptyState
          title="No characters yet"
          description="Characters will show up here once they are added."
        />
      )}
    </>
  )
}
