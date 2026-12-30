import { Link } from "@tanstack/react-router"
import { PlayIcon } from "lucide-react"

import type { Clip, Laugh } from "@/api/client"
import { Button } from "@/components/ui/button"
import {
  Item,
  ItemActions,
  ItemContent,
  ItemDescription,
  ItemGroup,
  ItemTitle,
} from "@/components/ui/item"
import { usePlayer } from "@/features/player/usePlayer"

type LaughListProps = {
  laughs: Laugh[]
  /** Off on a character's own page. */
  showCharacter?: boolean
}

export function LaughList({ laughs, showCharacter = true }: LaughListProps) {
  return (
    <ItemGroup>
      {laughs.map((laugh) => (
        <Item
          key={`${laugh.character.slug}/${laugh.romanized}`}
          role="listitem"
          variant="outline"
        >
          <ItemContent>
            <ItemTitle>
              {laugh.romanized}
              {laugh.japanese && (
                <span lang="ja" className="text-muted-foreground">
                  {laugh.japanese}
                </span>
              )}
            </ItemTitle>
            {showCharacter && (
              <ItemDescription>
                <Link
                  to="/characters/$slug"
                  params={{ slug: laugh.character.slug }}
                >
                  {laugh.character.name}
                </Link>
              </ItemDescription>
            )}
            {laugh.notes && <ItemDescription>{laugh.notes}</ItemDescription>}
          </ItemContent>
          {laugh.clips.length > 0 && (
            <ItemActions className="flex-wrap">
              {laugh.clips.map((clip, index) => (
                <ClipButton key={index} laugh={laugh} clip={clip} />
              ))}
            </ItemActions>
          )}
        </Item>
      ))}
    </ItemGroup>
  )
}

function ClipButton({ laugh, clip }: { laugh: Laugh; clip: Clip }) {
  const play = usePlayer()
  const source = describeSource(clip)
  const title = `${laugh.character.name}: ${laugh.romanized}, ${source}`
  return (
    <Button
      variant="outline"
      size="sm"
      aria-label={`Play ${title}`}
      onClick={() => play({ url: clip.url, title })}
    >
      <PlayIcon data-icon="inline-start" />
      {source}
    </Button>
  )
}

function describeSource({ source, source_number, timestamp_ms }: Clip) {
  const name = source === "episode" ? "Episode" : "Chapter"
  const at = timestamp_ms === null ? "" : ` at ${formatTime(timestamp_ms)}`
  return `${name} ${source_number}${at}`
}

function formatTime(ms: number) {
  const seconds = Math.floor(ms / 1000)
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`
}
