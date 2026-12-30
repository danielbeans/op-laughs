import createClient from "openapi-fetch"

import type { components, paths } from "./schema.gen"

export type Character = components["schemas"]["CharacterResponse"]
export type Clip = components["schemas"]["ClipResponse"]
export type Laugh = components["schemas"]["LaughResponse"]

export const client = createClient<paths>({ baseUrl: window.location.origin })

export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = "ApiError"
    this.status = status
  }
}

/** The response body, or an ApiError, which is what TanStack Query expects. */
export async function unwrap<T>(
  request: Promise<{
    data?: T
    error?: { detail: string }
    response: Response
  }>
): Promise<T> {
  const { data, error, response } = await request
  if (data === undefined) {
    // A proxy in front of the API can fail without our error body.
    throw new ApiError(response.status, error?.detail ?? "Request failed")
  }
  return data
}
