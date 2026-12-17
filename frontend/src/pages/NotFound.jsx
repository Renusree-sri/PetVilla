
import { Link } from 'react-router'

function NotFound() {
  return (
    <div className="page-title">
      <h2>404 - Page Not Found</h2>
      <Link to="/">Go Home</Link>
    </div>
  )
}

export default NotFound
