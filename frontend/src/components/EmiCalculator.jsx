import { useState } from 'react'
import { rupees, shortPrice } from '../services/format.js'

/** Estimated monthly home loan instalment for a property that is for sale. */
export default function EmiCalculator({ price }) {
  const [down, setDown] = useState(20)
  const [rate, setRate] = useState(8.5)
  const [years, setYears] = useState(20)

  const loan = price * (1 - down / 100)
  const r = rate / 1200
  const n = years * 12
  const emi = (loan * r * (1 + r) ** n) / ((1 + r) ** n - 1)

  const slider = (label, value, set, min, max, step, unit) => (
    <label className="slider">
      <span>{label}<strong>{value}{unit}</strong></span>
      <input type="range" min={min} max={max} step={step} value={value} onChange={(e) => set(Number(e.target.value))} />
    </label>
  )

  return (
    <section className="card panel">
      <h2>EMI calculator</h2>
      <div className="emi-total">
        <span className="muted">Estimated monthly EMI</span>
        <strong>{rupees(emi)}</strong>
        <span className="muted">Loan {shortPrice(loan)} · Total interest {shortPrice(emi * n - loan)}</span>
      </div>
      {slider('Down payment', down, setDown, 10, 90, 5, '%')}
      {slider('Interest rate', rate, setRate, 6, 14, 0.1, '%')}
      {slider('Loan period', years, setYears, 5, 30, 1, ' years')}
      <p className="muted small">An estimate only. Your bank's terms may differ.</p>
    </section>
  )
}
