export default function AuthLayout({ title, subtitle, children }) {
  return (
    <div className="container section">
      <div className="auth card">
        <div className="auth-art">
          <h2>Your next home is a few clicks away.</h2>
          <ul>
            <li>Save homes you like</li>
            <li>See owner contact details</li>
            <li>List your own property free</li>
          </ul>
        </div>
        <div className="auth-form">
          <h1>{title}</h1>
          <p className="muted">{subtitle}</p>
          {children}
        </div>
      </div>
    </div>
  )
}
