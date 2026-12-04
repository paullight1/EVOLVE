import Image from "next/image"
import Link from "next/link"

type HeroProps = {
  image: string
  heading: string
  paragraph: string
  buttons: { label: string; path: string }[]
}

export const Hero = ({ image, heading, paragraph, buttons }: HeroProps) => (
  <section
    aria-labelledby="marketplace-heading"
    className="container grid w-full overflow-hidden bg-[#332248] text-white lg:grid-cols-2"
  >
    <div className="flex flex-col justify-center gap-5 px-6 py-10 sm:p-10 lg:p-16">
      <h1
        id="marketplace-heading"
        className="max-w-lg text-4xl font-semibold leading-tight tracking-tight md:text-6xl"
      >
        {heading}
      </h1>
      <p className="max-w-md text-base leading-relaxed text-[#eee3fa] md:text-lg">
        {paragraph}
      </p>
      <div className="mt-2 flex flex-wrap gap-3">
        {buttons.map(({ label, path }, index) => (
          <Link
            key={path}
            href={path}
            className={`inline-flex min-h-11 items-center justify-center rounded-sm border px-5 py-3 text-sm font-semibold focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-white ${index === 0 ? "border-white bg-white text-[#332248] hover:bg-[#f1e6fa]" : "border-[#b29ac8] text-white hover:bg-[#48345e]"}`}
          >
            {label}
          </Link>
        ))}
      </div>
    </div>
    <div className="relative aspect-[16/9] overflow-hidden lg:aspect-auto lg:min-h-96">
      <Image
        src={image}
        alt=""
        fill
        priority
        sizes="(min-width: 1024px) 50vw, 100vw"
        className="object-cover"
      />
    </div>
  </section>
)
