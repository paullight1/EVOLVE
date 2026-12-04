import LocalizedClientLink from "@/components/molecules/LocalizedLink/LocalizedLink"
import { listCategories } from "@/lib/data/categories"

export async function HomeCategories({ heading }: { heading: string }) {
  const { parentCategories } = await listCategories()
  if (parentCategories.length === 0) return null

  return (
    <section aria-labelledby="category-heading" className="w-full py-6">
      <h2 id="category-heading" className="heading-lg mb-5 text-primary">
        {heading}
      </h2>
      <ul className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {parentCategories.map(({ id, name, handle }) => (
          <li key={id}>
            <LocalizedClientLink
              href={`/categories/${handle}`}
              className="flex min-h-14 items-center justify-between gap-3 rounded-sm border bg-white px-5 py-4 font-semibold text-[#332248] hover:border-[#765297] hover:bg-[#faf6fe] focus-visible:outline focus-visible:outline-2"
            >
              {name}
              <span aria-hidden="true">→</span>
            </LocalizedClientLink>
          </li>
        ))}
      </ul>
    </section>
  )
}
