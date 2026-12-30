// Loading, empty and error states shared by the pages.
export function CardSkeletons({ count = 6 }) {
  return (
    <div className="grid" aria-busy="true" aria-label="Loading">
      {Array.from({ length: count }, (_, i) => (
        <div className="card skeleton-card" key={i}>
          <div className="skeleton skeleton-media" />
          <div className="card-body">
            <div className="skeleton skeleton-line" />
            <div className="skeleton skeleton-line short" />
            <div className="skeleton skeleton-line" />
          </div>
        </div>
      ))}
    </div>
  )
}

export function Empty({ title, text, children }) {
  return (
    <div className="state card">
      <div className="state-icon">🏡</div>
      <h3>{title}</h3>
      {text && <p className="muted">{text}</p>}
      {children}
    </div>
  )
}

export function ErrorState({ message, onRetry }) {
  return (
    <div className="state card" role="alert">
      <div className="state-icon">⚠️</div>
      <h3>Something went wrong</h3>
      <p className="muted">{message}</p>
      {onRetry && <button className="btn btn-primary" onClick={onRetry}>Try again</button>}
    </div>
  )
}

export const Spinner = () => <div className="spinner" aria-label="Loading" />
