import type { Character } from "@/api/client"
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar"

/** Decorative: always shown next to the character's name. */
export function CharacterAvatar({ character }: { character: Character }) {
  return (
    <Avatar size="lg" aria-hidden>
      {character.portrait_url && (
        <AvatarImage src={character.portrait_url} alt="" />
      )}
      <AvatarFallback>{character.name.slice(0, 1)}</AvatarFallback>
    </Avatar>
  )
}
