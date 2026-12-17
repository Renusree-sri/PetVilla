
import { Link } from 'react-router'

function Header() {
  return (
    <header className="header">
      <Link to="/" className="logo">
        🐾 PetVilla
      </Link>

      <nav className="nav">
        <Link to="/">Home</Link>
        <Link to="/products">Products</Link>
        <Link to="/login">Login</Link>
        <Link to="/register">Register</Link>
        <Link to="/cart">Cart</Link>
      </nav>
    </header>
  )
}

export default Header
