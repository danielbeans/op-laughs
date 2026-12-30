import { useRouter } from "@tanstack/react-router"

import {
  Alert,
  AlertAction,
  AlertDescription,
  AlertTitle,
} from "@/components/ui/alert"
import { Button } from "@/components/ui/button"

export function PageError() {
  const router = useRouter()
  return (
    <Alert variant="destructive">
      <AlertTitle>This page couldn&apos;t be loaded</AlertTitle>
      <AlertDescription>
        Check your connection, then try again.
      </AlertDescription>
      <AlertAction>
        <Button
          variant="outline"
          size="sm"
          onClick={() => void router.invalidate()}
        >
          Try again
        </Button>
      </AlertAction>
    </Alert>
  )
}
