import Image from "next/image"

export function MarketplaceWordmark() {
  return (
    <span className="inline-flex items-center gap-2 whitespace-nowrap text-[#332248]">
      <Image src="/marketplace.svg" width={32} height={32} alt="" />
      <span className="flex flex-col text-left">
        <span className="text-lg font-bold leading-none">Evolve</span>
        <span className="mt-1 text-[10px] font-semibold uppercase leading-none tracking-widest">
          Marketplace
        </span>
      </span>
    </span>
  )
}
