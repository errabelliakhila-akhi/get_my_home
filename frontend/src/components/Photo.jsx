const FALLBACK = '/images/placeholder.svg'

/** An image that shows a drawing of a house if the link is missing or broken. */
export default function Photo({ src, alt, ...rest }) {
  return (
    <img src={src || FALLBACK} alt={alt} loading="lazy" {...rest}
      onError={(e) => { if (!e.currentTarget.src.endsWith(FALLBACK)) e.currentTarget.src = FALLBACK }} />
  )
}
