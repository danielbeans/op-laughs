import { Link } from "@tanstack/react-router"

import { EmptyState } from "@/components/EmptyState"
import { buttonVariants } from "@/components/ui/button"

export function PageNotFound() {
  return (
    <EmptyState
      title="Page not found"
      description="There is nothing at this address."
    >
      <Link to="/" className={buttonVariants({ variant: "outline" })}>
        Browse laughs
      </Link>
    </EmptyState>
  )
}
