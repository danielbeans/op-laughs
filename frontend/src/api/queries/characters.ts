import { queryOptions } from "@tanstack/react-query"

import { client, unwrap } from "@/api/client"

export const charactersQuery = () =>
  queryOptions({
    queryKey: ["characters"],
    queryFn: ({ signal }) =>
      unwrap(client.GET("/api/v1/characters", { signal })),
  })

export const characterQuery = (slug: string) =>
  queryOptions({
    queryKey: ["characters", slug],
    queryFn: ({ signal }) =>
      unwrap(
        client.GET("/api/v1/characters/{slug}", {
          params: { path: { slug } },
          signal,
        })
      ),
  })
