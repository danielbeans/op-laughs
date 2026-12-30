import { QueryClientProvider } from "@tanstack/react-query"
import { createMemoryHistory, RouterProvider } from "@tanstack/react-router"
import { fireEvent, render, screen, within } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { http, HttpResponse } from "msw"
import { expect, test } from "vitest"

import type { Character, Laugh } from "@/api/client"
import { createAppRouter, createQueryClient } from "@/router"
import { server } from "./server"

const luffy: Character = {
  slug: "monkey-d-luffy",
  name: "Monkey D. Luffy",
  epithet: "Straw Hat",
  portrait_url: null,
}
const shishishi: Laugh = {
  character: { slug: luffy.slug, name: luffy.name },
  romanized: "Shishishi",
  japanese: "ししし",
  notes: null,
  clips: [
    {
      url: "http://s3.test/a.mp3",
      content_type: "audio/mpeg",
      duration_ms: 1500,
      source: "episode",
      source_number: 4,
      timestamp_ms: 61_000,
    },
    {
      url: "http://s3.test/b.mp3",
      content_type: "audio/mpeg",
      duration_ms: 900,
      source: "chapter",
      source_number: 1,
      timestamp_ms: null,
    },
  ],
}
const zehahaha: Laugh = {
  character: { slug: "marshall-d-teach", name: "Marshall D. Teach" },
  romanized: "Zehahaha",
  japanese: null,
  notes: null,
  clips: [],
}

/** Answers like the API does, from these rows. */
function serve(characters: Character[], laughs: Laugh[]) {
  server.use(
    http.get("*/api/v1/characters", () => HttpResponse.json(characters)),
    http.get("*/api/v1/characters/:slug", ({ params }) => {
      const character = characters.find(({ slug }) => slug === params.slug)
      return character
        ? HttpResponse.json(character)
        : HttpResponse.json({ detail: "Character not found" }, { status: 404 })
    }),
    http.get("*/api/v1/laughs", ({ request }) => {
      const search = new URL(request.url).searchParams
      const q = (search.get("q") ?? "").toLowerCase()
      const slug = search.get("character")
      return HttpResponse.json(
        laughs.filter(
          ({ romanized, character }) =>
            romanized.toLowerCase().includes(q) &&
            (slug === null || slug === character.slug)
        )
      )
    })
  )
}

function open(path: string) {
  const queryClient = createQueryClient()
  const history = createMemoryHistory({ initialEntries: [path] })
  const router = createAppRouter(queryClient, history)
  render(
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  )
  return router
}

test.each([
  ["/", "No laughs yet"],
  ["/?q=shi", "No matches"],
  ["/characters", "No characters yet"],
  ["/characters/nobody", "Character not found"],
  ["/nowhere", "Page not found"],
])("%s works with an empty catalog", async (path, message) => {
  serve([], [])
  open(path)
  expect(await screen.findByText(message)).toBeVisible()
  expect(screen.queryByRole("alert")).not.toBeInTheDocument()
})

test("a character without laughs still has a page", async () => {
  serve([luffy], [])
  open("/characters/monkey-d-luffy")
  expect(
    await screen.findByRole("heading", { name: "Monkey D. Luffy" })
  ).toBeVisible()
  expect(screen.getByText("No laughs yet")).toBeVisible()
})

test("from the character list to that character's laughs only", async () => {
  serve([luffy], [shishishi, zehahaha])
  open("/characters")
  await userEvent.click(
    await screen.findByRole("link", { name: /Monkey D. Luffy/ })
  )
  expect(await screen.findByText("Shishishi")).toBeVisible()
  expect(screen.queryByText("Zehahaha")).not.toBeInTheDocument()
})

test("search filters, lives in the URL, and follows the back button", async () => {
  serve([luffy], [shishishi, zehahaha])
  const router = open("/")
  const input = await screen.findByRole("searchbox")
  expect(screen.getByText("Zehahaha")).toBeVisible()

  await userEvent.type(input, " shi {Enter}")
  await expect.poll(() => screen.queryByText("Zehahaha")).toBeNull()
  expect(screen.getByText("Shishishi")).toBeVisible()
  expect(router.state.location.search).toEqual({ q: "shi" })

  router.history.back()
  expect(await screen.findByText("Zehahaha")).toBeVisible()
  expect(screen.getByRole("searchbox")).toHaveValue("")
})

test("a numeric search in the URL stays text", async () => {
  serve([], [])
  open("/?q=100")
  expect(await screen.findByRole("searchbox")).toHaveValue("100")
})

test("one player at a time, and a failed clip says so", async () => {
  serve([luffy], [shishishi])
  open("/")
  const first = await screen.findByRole("button", {
    name: "Play Monkey D. Luffy: Shishishi, Episode 4 at 1:01",
  })
  expect(screen.queryByRole("region", { name: "Player" })).toBeNull()

  await userEvent.click(first)
  await userEvent.click(
    screen.getByRole("button", {
      name: "Play Monkey D. Luffy: Shishishi, Chapter 1",
    })
  )
  const audio = document.querySelectorAll("audio")
  expect(audio).toHaveLength(1)
  expect(audio[0]).toHaveAttribute("src", "http://s3.test/b.mp3")

  fireEvent.error(audio[0] as HTMLAudioElement)
  const player = screen.getByRole("region", { name: "Player" })
  expect(within(player).getByRole("alert")).toBeVisible()

  await userEvent.click(first)
  expect(document.querySelector("audio")).toHaveAttribute(
    "src",
    "http://s3.test/a.mp3"
  )
})

test("an API outage can be retried", async () => {
  server.use(
    http.get("*/api/v1/laughs", () => new HttpResponse(null, { status: 502 }))
  )
  open("/")
  const retry = await screen.findByRole("button", { name: "Try again" })
  serve([], [])
  await userEvent.click(retry)
  expect(await screen.findByText("No laughs yet")).toBeVisible()
})
