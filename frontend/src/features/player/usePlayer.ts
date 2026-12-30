import { createContext, useContext } from "react"

export type Track = { url: string; title: string }

export const PlayerContext = createContext<((track: Track) => void) | null>(
  null
)

/** Returns a function that plays a clip from the start, replacing the current one. */
export function usePlayer() {
  const play = useContext(PlayerContext)
  if (play === null) {
    throw new Error("usePlayer must be used within a PlayerProvider")
  }
  return play
}
