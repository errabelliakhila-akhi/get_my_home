import { useEffect, useRef } from 'react'

export default function ConfirmDialog({ title, text, confirmLabel = 'Delete', onConfirm, onCancel }) {
  const ref = useRef(null)
  useEffect(() => { if (!ref.current.open) ref.current.showModal() }, [])

  return (
    <dialog ref={ref} className="card dialog" onCancel={onCancel}>
      <h3>{title}</h3>
      <p className="muted">{text}</p>
      <div className="actions">
        <button className="btn btn-ghost" onClick={onCancel}>Cancel</button>
        <button className="btn btn-danger" onClick={onConfirm}>{confirmLabel}</button>
      </div>
    </dialog>
  )
}
