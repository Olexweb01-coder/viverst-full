import { Link, NavLink } from 'react-router-dom'
import { ShoppingBag, ArrowUpRight, UserRound } from 'lucide-react'
import lockup from '@brand-assets/shop/lockup.webp'
import { useCart } from '../lib/cartContext.js'
import { useAuth } from '../lib/authContext.js'
import { SHOP } from '../lib/config.js'

export default function Header() {
  const { count } = useCart()
  const { user } = useAuth()
  return (
    <header className="shop-header">
      <div className="container shop-header-inner">
        <Link to="/" className="shop-brand" aria-label={`${SHOP.name} home`}><img src={lockup} alt="Shop Agro by Viverst" width="160" height="44" /></Link>
        <nav className="shop-nav" aria-label="Shop">
          <NavLink to="/" end>Home</NavLink>
          <NavLink to="/products">Products</NavLink>
          <a href={SHOP.parentUrl} className="shop-nav-ext">Viverst Agro <ArrowUpRight size={14} aria-hidden="true" /></a>
        </nav>
        <Link to="/account" className="cart-link account-link" aria-label={user ? 'Your account' : 'Sign in'}><UserRound size={20} aria-hidden="true" /></Link>
        <Link to="/cart" className="cart-link" aria-label={`Cart, ${count} item${count === 1 ? '' : 's'}`}>
          <ShoppingBag size={20} aria-hidden="true" />{count > 0 && <span className="cart-count">{count}</span>}
        </Link>
      </div>
    </header>
  )
}
