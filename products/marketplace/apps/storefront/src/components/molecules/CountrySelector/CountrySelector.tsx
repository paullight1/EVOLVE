"use client"

import {
  Listbox,
  ListboxButton,
  ListboxOption,
  ListboxOptions,
  Transition,
} from "@headlessui/react"
import { Fragment, useMemo } from "react"

import { useRouter } from "next/navigation"
import { HttpTypes } from "@medusajs/types"

import { useLocale } from "@/components/providers/Locale/LocaleProvider"
import { updateRegionWithValidation } from "@/lib/data/cart"
import { Label } from "@medusajs/ui"
import { toast } from "@/lib/helpers/toast"

type CountryOption = {
  country: string
  region: string
  label: string
}

type CountrySelectProps = {
  regions: HttpTypes.StoreRegion[]
}

const CountrySelect = ({ regions }: CountrySelectProps) => {
  const countryCode = useLocale()
  const router = useRouter()

  const options = useMemo(() => {
    return regions.flatMap(region =>
      (region.countries || []).flatMap(country =>
        country.iso_2 ? [{
          country: country.iso_2,
          label: country.display_name || country.iso_2.toUpperCase(),
          region: region.id,
        }] : [],
      ),
    ).sort((a, b) => a.label.localeCompare(b.label))
  }, [regions])

  const current = options.find(option => option.country === countryCode)

  const handleChange = async (option: CountryOption) => {
    try {
      const currentPath = window.location.pathname.split(`/${countryCode}`)[1] ?? ""
      const result = await updateRegionWithValidation(option.country, currentPath)
      
      if (result.removedItems.length > 0) {
        const itemsList = result.removedItems.join(", ")
        toast.info({
          title: "Cart updated",
          description: `${itemsList} ${result.removedItems.length === 1 ? "is" : "are"} not available in ${option.label} and ${result.removedItems.length === 1 ? "was" : "were"} removed from your cart.`,
        })
      }

      router.push(result.newPath)
      router.refresh()
    } catch (error: any) {
      toast.error({
        title: "Error switching region",
        description: error?.message || "Failed to update region. Please try again.",
      })
    }
  }

  return (
    <div className="md:flex gap-2 items-center justify-end relative">
      <Label className="label-md hidden md:block">Shipping to</Label>
      <div>
        <Listbox
          onChange={handleChange}
          value={current}
          disabled={!options.length}
        >
          <ListboxButton
            aria-label={`Shipping destination: ${current?.label || countryCode.toUpperCase()}`}
            className="flex h-10 min-w-14 items-center justify-center gap-2 rounded-lg border px-2 text-sm focus-visible:outline focus-visible:outline-2"
          >
            {(current?.country || countryCode).toUpperCase()}
            <span aria-hidden="true">⌄</span>
          </ListboxButton>
          <div className="flex relative w-16">
            <Transition
              as={Fragment}
              leave="transition ease-in duration-150"
              leaveFrom="opacity-100"
              leaveTo="opacity-0"
            >
              <ListboxOptions className="no-scrollbar absolute z-20 overflow-auto text-small-regular bg-white border rounded-lg border-top-0 max-h-60 focus:outline-none sm:text-sm">
                {options.map((o) => {
                  return (
                    <ListboxOption
                      key={o.country}
                      value={o}
                      className="cursor-pointer select-none relative w-16 hover:bg-gray-50 py-2 border-b"
                    >
                      <span className="flex items-center gap-x-2 pl-2">
                        {o?.country?.toUpperCase()}
                      </span>
                    </ListboxOption>
                  )
                })}
              </ListboxOptions>
            </Transition>
          </div>
        </Listbox>
      </div>
    </div>
  )
}

export default CountrySelect
