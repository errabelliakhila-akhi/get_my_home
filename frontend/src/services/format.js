const number = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 })
const trim = (value) => Number(value.toFixed(2)).toString()

export const rupees = (value) => `₹${number.format(value)}`

/** Short Indian style: ₹3.25 Cr, ₹62 L, ₹38,000 */
export function shortPrice(value) {
  if (value >= 1e7) return `₹${trim(value / 1e7)} Cr`
  if (value >= 1e5) return `₹${trim(value / 1e5)} L`
  return rupees(value)
}

export const priceLabel = (p) => `${shortPrice(p.price)}${p.listing_type === 'RENT' ? '/mo' : ''}`
export const bedLabel = (n) => (n === 0 ? 'No bedrooms' : `${n} BHK`)
export const titleCase = (text) =>
  text.toLowerCase().split('_').map((w) => w[0].toUpperCase() + w.slice(1)).join(' ')
export const shortDate = (iso) =>
  new Date(iso).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
