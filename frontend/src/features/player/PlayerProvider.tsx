import { type ReactNode, useCallback, useState } from "react"

import { PlayerContext, type Track } from "./usePlayer"

/** Owns the only audio element, so one laugh plays at a time. */
export function PlayerProvider({ children }: { children: ReactNode }) {
  const [current, setCurrent] = useState<{ track: Track; id: number }>()

  const play = useCallback((track: Track) => {
    setCurrent((previous) => ({ track, id: (previous?.id ?? 0) + 1 }))
  }, [])

  return (
    <PlayerContext value={play}>
      {children}
      {/* A new key per play restarts the clip, even when it is the same one. */}
      {current && <PlayerBar key={current.id} track={current.track} />}
    </PlayerContext>
  )
}

function PlayerBar({ track }: { track: Track }) {
  const [failed, setFailed] = useState(false)
  return (
    <section
      aria-label="Player"
      className="sticky bottom-0 border-t bg-background"
    >
      <div className="mx-auto flex max-w-3xl flex-wrap items-center gap-4 px-4 py-3">
        <p className="min-w-0 flex-1 truncate text-sm">{track.title}</p>
        {failed ? (
          <p role="alert" className="text-sm text-destructive">
            This clip couldn&apos;t be played.
          </p>
        ) : (
          <audio
            controls
            autoPlay
            src={track.url}
            aria-label={track.title}
            onError={() => setFailed(true)}
          />
        )}
      </div>
    </section>
  )
}
