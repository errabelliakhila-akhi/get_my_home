export default function Pagination({ page, pages, onPage }) {
  if (pages <= 1) return null
  // first, last and the pages around the current one
  const numbers = [...new Set([1, page - 1, page, page + 1, pages])].filter((n) => n >= 1 && n <= pages)

  return (
    <nav className="pagination" aria-label="Pages">
      <button disabled={page <= 1} onClick={() => onPage(page - 1)}>Previous</button>
      {numbers.map((n, i) => (
        <span key={n}>
          {i > 0 && n - numbers[i - 1] > 1 && <span className="muted">… </span>}
          <button className={n === page ? 'active' : ''} aria-current={n === page ? 'page' : undefined}
            onClick={() => onPage(n)}>{n}</button>
        </span>
      ))}
      <button disabled={page >= pages} onClick={() => onPage(page + 1)}>Next</button>
    </nav>
  )
}
