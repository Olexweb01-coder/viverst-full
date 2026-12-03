import { Link } from 'react-router-dom'
import { SocialLinks, whatsappUrl, whatsappMessage } from '@viverst/ui'
import lockup from '@brand-assets/shop/lockup.webp'
import { SHOP, SOCIALS } from '../lib/config.js'

export default function Footer({ contact, shopName }) {
  // the number set in the admin, when there is one; otherwise the standing one
  const phone = contact?.phone || SHOP.phone
  return (
    <footer className="shop-footer">
      <div className="container shop-footer-inner">
        <div><span className="shop-footer-logo"><img src={lockup} alt="Shop Agro by Viverst" width="109" height="30" /></span><p>Cleaned, graded and packed to move. Part of <a href={SHOP.groupUrl}>{SHOP.group}</a>.</p><SocialLinks brand={SHOP.parent} links={SOCIALS} className="shop-social" /></div>
        <div className="shop-footer-links">
          <Link to="/products">All products</Link>
          <Link to="/cart">Cart</Link>
          <a href={SHOP.parentUrl}>agro.viverst.com</a>
          {contact?.email && <a href={`mailto:${contact.email}`}>{contact.email}</a>}
          <a href={`tel:${phone.replace(/[^\d+]/g, '')}`}>{phone}</a>
          <a href={whatsappUrl(contact?.whatsapp || SHOP.whatsapp, whatsappMessage({ business: shopName || SHOP.name, site: SHOP.url }))}
             target="_blank" rel="noopener noreferrer">Chat on WhatsApp</a>
        </div>
        <p className="shop-footer-small">© {new Date().getFullYear()} {SHOP.group}. {SHOP.city}, {SHOP.country}.</p>
      </div>
    </footer>
  )
}
