import "@testing-library/jest-dom/vitest"
import { cleanup } from "@testing-library/react"
import { afterAll, afterEach } from "vitest"

import { server } from "./server"

// Before the test file loads, because the API client keeps the fetch it finds.
server.listen({ onUnhandledFrame: "error" })
// jsdom has no layout; the router resets scroll on navigation.
window.scrollTo = () => {}

afterEach(() => {
  cleanup()
  server.resetHandlers()
})
afterAll(() => server.close())
