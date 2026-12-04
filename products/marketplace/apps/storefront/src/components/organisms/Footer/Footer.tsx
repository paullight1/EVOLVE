import { MarketplaceWordmark } from "@/components/atoms/MarketplaceWordmark"
import LocalizedClientLink from "@/components/molecules/LocalizedLink/LocalizedLink"
import footerLinks from "@/data/footerLinks"

export function Footer() {
  return (
    <footer
      className="container flex flex-col gap-6 border-t p-6 md:flex-row md:items-center md:justify-between"
      data-testid="footer"
    >
      <LocalizedClientLink href="/">
        <MarketplaceWordmark />
      </LocalizedClientLink>
      <nav
        aria-label="Marketplace"
        className="flex flex-wrap items-center gap-x-6 gap-y-3 text-sm"
      >
        {footerLinks.map(({ label, path }) => (
          <LocalizedClientLink
            key={path}
            href={path}
            className="py-2 underline-offset-4 hover:underline"
          >
            {label}
          </LocalizedClientLink>
        ))}
        <a
          href={process.env.NEXT_PUBLIC_VENDOR_URL || "http://localhost:7002"}
          className="py-2 font-semibold underline-offset-4 hover:underline"
        >
          Seller workspace
        </a>
      </nav>
    </footer>
  )
}
