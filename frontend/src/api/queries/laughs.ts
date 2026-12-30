import { queryOptions } from "@tanstack/react-query"

import { client, unwrap } from "@/api/client"

type LaughFilters = { characterSlug?: string; q?: string }

export const laughsQuery = ({ characterSlug, q }: LaughFilters = {}) =>
  queryOptions({
    queryKey: ["laughs", { characterSlug, q }],
    queryFn: ({ signal }) =>
      unwrap(
        client.GET("/api/v1/laughs", {
          params: { query: { character: characterSlug, q } },
          signal,
        })
      ),
    // Clip URLs expire after an hour; keep those on an open page usable.
    refetchInterval: 45 * 60 * 1000,
  })
