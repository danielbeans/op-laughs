import { useNavigate } from "@tanstack/react-router"
import { useState } from "react"

import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"

/** The submitted search lives in the URL; only the text being typed is local. */
export function LaughSearch({ q }: { q: string }) {
  const navigate = useNavigate()
  const [submitted, setSubmitted] = useState(q)
  const [draft, setDraft] = useState(q)
  if (q !== submitted) {
    // The URL changed, for example through the back button.
    setSubmitted(q)
    setDraft(q)
  }

  return (
    <form
      role="search"
      className="flex gap-2"
      onSubmit={(event) => {
        event.preventDefault()
        void navigate({ to: "/", search: { q: draft.trim() || undefined } })
      }}
    >
      <Input
        type="search"
        aria-label="Search laughs"
        placeholder="Search by laugh or character"
        maxLength={100}
        value={draft}
        onChange={(event) => setDraft(event.target.value)}
      />
      <Button type="submit">Search</Button>
    </form>
  )
}
