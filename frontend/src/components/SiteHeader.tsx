import { Link, linkOptions } from "@tanstack/react-router"

import { buttonVariants } from "@/components/ui/button"

const links = [
  linkOptions({
    to: "/",
    children: "Laughs",
    activeOptions: { exact: true, includeSearch: false },
  }),
  linkOptions({ to: "/characters", children: "Characters" }),
]

export function SiteHeader() {
  return (
    <header className="border-b">
      <div className="mx-auto flex max-w-3xl items-center gap-4 px-4 py-3">
        <span className="font-heading font-medium">OP Laughs</span>
        <nav aria-label="Main" className="flex gap-1">
          {links.map((link) => (
            <Link
              key={link.to}
              {...link}
              className={buttonVariants({ variant: "ghost" })}
              activeProps={{ className: "bg-muted" }}
            />
          ))}
        </nav>
      </div>
    </header>
  )
}
