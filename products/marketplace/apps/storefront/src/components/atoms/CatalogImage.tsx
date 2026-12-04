"use client"

import Image, { type ImageProps } from "next/image"
import { useState } from "react"

const bundledSeedImage = /^https:\/\/cdn\.jsdelivr\.net\/gh\/mercurjs\/mercur@main\/static\/([\w.-]+\.png)$/
const placeholder = "/images/placeholder.svg"

export default function CatalogImage({ src, alt, ...props }: ImageProps) {
  const localFile = typeof src === "string" ? bundledSeedImage.exec(src)?.[1] : null
  const image = localFile ? `/catalog/${localFile}` : src
  const [failed, setFailed] = useState<typeof src>()

  return (
    <Image
      {...props}
      src={failed === image ? placeholder : image}
      alt={alt}
      onError={() => setFailed(image)}
    />
  )
}
