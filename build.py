#!/usr/bin/env python3
"""Generates the public website pages. Edit content here, then run: python3 build.py"""
import os, glob, html, json, urllib.parse
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# ====== BUSINESS DETAILS ======
WHATSAPP = "7800604082"      # WhatsApp business number (10 digits) — the only contact number shown for now
EMAIL = ""                   # e.g. "hello@webworksindia.in" (leave "" to hide)
ADDRESS = ["Verma Complex, 1st Floor", "Near A-Mart Chauraha, Bal Nikunj School", "Sitapur Road, Lucknow 226021"]
MAP_Q = urllib.parse.quote("Verma Complex, Sitapur Road, Lucknow 226021")
SITE = "https://www.webworksindia.in"
pretty = lambda n: f"+91 {n[:5]} {n[5:]}"
wa = lambda msg: f"https://wa.me/91{WHATSAPP}?text={urllib.parse.quote(msg)}"
esc = lambda s: html.escape(s, quote=True)

# ====== PRICING (edit rates here; all amounts in ₹, GST extra) ======
# Starting price shown on every service page and the services list.
START_PRICE = {"websites": "₹14,999", "ecommerce": "₹49,999", "web-apps": "₹1,49,999", "erp-crm": "₹89,999",
               "seo": "₹11,999/mo", "automation": "₹14,999", "design": "₹24,999", "care": "₹1,499/mo"}
WEB_PACKAGES = [
 dict(name="Starter", price="₹14,999", note="one-time", for_="New businesses that need a clean, fast presence", time="2 weeks",
      items=["Up to 5 pages", "Mobile-first custom design", "Enquiry form, call and WhatsApp buttons", "Basic on-page SEO and sitemap", "Google Analytics and Search Console", "SSL, domain and hosting set up", "15 days of support after launch"]),
 dict(name="Business", price="₹29,999", note="one-time", for_="Growing businesses that want enquiries from Google", time="3 to 4 weeks", popular=True,
      items=["Up to 12 pages", "Everything in Starter", "Edit text, photos and blog yourself", "Google Business Profile setup", "On-page SEO with schema for every page", "Speed tuning for a 2-second mobile load", "Enquiries delivered to email and WhatsApp", "1 month of support after launch"]),
 dict(name="Premium", price="₹59,999", note="one-time", for_="Brands that want to stand out and convert", time="4 to 6 weeks",
      items=["Up to 25 pages", "Everything in Business", "Custom animations and 3D elements", "Hindi and English versions", "Leads into a simple CRM with follow-ups", "Service and area pages for local SEO", "Copywriting for key pages", "3 months of support after launch"]),
]
OTHER_PRICES = [
 ("Landing page", "₹9,999", "One focused page for an ad campaign or a single offer."),
 ("E-commerce store", "₹49,999", "Catalogue, UPI and cards, COD with OTP, shipping and GST invoices."),
 ("ERP and CRM software", "₹89,999", "Leads, billing, stock and staff in one system, built around your process."),
 ("Custom web app or SaaS", "₹1,49,999", "Portals, marketplaces and products with logins, payments and admin."),
 ("SEO and local search", "₹11,999 / month", "Technical fixes, content, Google Business Profile and a monthly report."),
 ("WhatsApp automation", "₹14,999 + ₹2,999 / month", "Official API setup, chatbot flows and automatic reminders."),
 ("UI/UX design", "₹24,999", "Research, wireframes and Figma screens with a design system."),
 ("Mobile-friendly redesign", "₹19,999", "Your existing site rebuilt fast and modern, without losing rankings."),
]
CARE_PLANS = [
 dict(name="Basic care", price="₹1,499", items=["Managed hosting and SSL", "Daily backups", "Security updates", "Uptime monitoring"]),
 dict(name="Growth care", price="₹3,999", popular=True, items=["Everything in Basic", "2 hours of changes every month", "Monthly speed and health report", "Priority WhatsApp support"]),
 dict(name="Pro care", price="₹7,999", items=["Everything in Growth", "6 hours of changes every month", "SEO health check every month", "Same-day fixes for urgent issues"]),
]
PRICING_FAQ = [
 ("Are these final prices?", "They are starting prices for the standard scope listed. After a short call we send a written quote with the exact scope and price, and that's what you pay."),
 ("Is GST included?", "No. GST at 18% is added to the invoice. Domain, hosting and third-party fees like payment gateways or WhatsApp API messages are billed at actual cost."),
 ("How do payments work?", "An advance to start, and the rest in milestones written into the proposal, for example on design approval and at launch. Larger projects are split into more milestones."),
 ("Do I pay for hosting separately?", "Hosting and domain are paid to the provider in your name, so you own them. We set everything up and can manage it on a care plan."),
 ("What if I need something not listed?", "Tell us what you need. Most projects are a mix of these, and we quote them together."),
]

S = 'fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
I = lambda d, vb="0 0 32 32": f'<svg viewBox="{vb}" {S} aria-hidden="true">{d}</svg>'
IC = {
 "web": I('<rect x="3" y="5" width="26" height="20" rx="2.5"/><path d="M3 10h26M7 7.5h.01M10 7.5h.01M8 15h9M8 19h6M21 14h4v6h-4z"/>'),
 "cart": I('<path d="M3 5h4l3 14h14l3-10H9"/><circle cx="12" cy="25" r="2"/><circle cx="22" cy="25" r="2"/>'),
 "app": I('<rect x="4" y="4" width="10" height="10" rx="2"/><rect x="18" y="4" width="10" height="10" rx="2"/><rect x="4" y="18" width="10" height="10" rx="2"/><path d="M23 18v10M18 23h10"/>'),
 "erp": I('<path d="M4 27h24"/><rect x="6" y="15" width="5" height="12"/><rect x="13.5" y="9" width="5" height="18"/><rect x="21" y="5" width="5" height="22"/>'),
 "seo": I('<circle cx="14" cy="14" r="8"/><path d="m20 20 7 7M10 15l3-3 2 2 4-4"/>'),
 "bot": I('<path d="M6 25.5 7.5 21A10.5 10.5 0 1 1 11 24.5z"/><path d="M12 13h.01M16 13h.01M20 13h.01"/>'),
 "design": I('<path d="M5 27 7 20 21 6l5 5-14 14z"/><path d="M18 9l5 5M7 20l5 5"/>'),
 "shield": I('<path d="M16 3 27 7v8c0 7-5 12-11 14C10 27 5 22 5 15V7z"/><path d="m11 16 3.5 3.5L21 13"/>'),
 "phone": I('<path d="M7 4h5l2.5 6.5L11 12.5a15 15 0 0 0 8.5 8.5l2-3.5L28 20v5a3 3 0 0 1-3 3C14 28 4 18 4 7a3 3 0 0 1 3-3z"/>'),
 "pin": I('<path d="M16 29s-9-8-9-15a9 9 0 0 1 18 0c0 7-9 15-9 15z"/><circle cx="16" cy="14" r="3.2"/>'),
 "mail": I('<rect x="4" y="7" width="24" height="18" rx="2.5"/><path d="m4 9 12 8 12-8"/>'),
 "arrow": I('<path d="M7 16h18M18 9l7 7-7 7"/>'),
 "local": I('<path d="M16 29s-9-8-9-15a9 9 0 0 1 18 0c0 7-9 15-9 15z"/><circle cx="16" cy="14" r="3.2"/>'),
 "code": I('<path d="m11 9-7 7 7 7M21 9l7 7-7 7M18 6l-4 20"/>'),
 "handshake": I('<path d="M4 14l6-6 6 3 6-3 6 6-9 9a2 2 0 0 1-3 0L4 14z"/><path d="M13 17l3 3"/>'),
 "clock": I('<circle cx="16" cy="16" r="12"/><path d="M16 9v7l5 3"/>'),
 "pipe": I('<rect x="3" y="6" width="7" height="20" rx="1.5"/><rect x="12.5" y="6" width="7" height="14" rx="1.5"/><rect x="22" y="6" width="7" height="9" rx="1.5"/>'),
 "bell": I('<path d="M8 22V14a8 8 0 0 1 16 0v8l2 3H6z"/><path d="M13 28h6"/>'),
 "rupee": I('<path d="M9 6h14M9 12h14M9 6h4a6 6 0 0 1 0 12H9l11 10"/>'),
 "team": I('<circle cx="11" cy="11" r="4"/><circle cx="23" cy="12" r="3"/><path d="M3 27a8 8 0 0 1 16 0M19 22a6 6 0 0 1 10 5"/>'),
 "inbox": I('<path d="M4 18h7l2 3h6l2-3h7"/><path d="M4 18 8 6h16l4 12v7H4z"/>'),
 "tpl": I('<rect x="5" y="4" width="22" height="24" rx="2.5"/><path d="M10 10h12M10 15h12M10 20h7"/><path d="m20 22 2 2 4-4"/>'),
 "mega": I('<path d="M5 13v6h4l10 6V7L9 13z"/><path d="M23 12a5 5 0 0 1 0 8M9 19l2 7h3l-1-7"/>'),
 "spark": I('<path d="M16 3c1 6 3 9 9 10-6 1-8 4-9 10-1-6-3-9-9-10 6-1 8-4 9-10z"/><path d="M26 22c.4 2 1 3 3 3.5-2 .5-2.6 1.5-3 3.5-.4-2-1-3-3-3.5 2-.5 2.6-1.5 3-3.5z"/>'),
 "tag": I('<path d="M4 15V5h10l14 14-10 10z"/><circle cx="10" cy="11" r="2"/>'),
 "qr": I('<rect x="4" y="4" width="9" height="9" rx="1"/><rect x="19" y="4" width="9" height="9" rx="1"/><rect x="4" y="19" width="9" height="9" rx="1"/><path d="M19 19h3v3h-3zM25 19h3M19 25h3M25 25h3v3h-3z"/>'),
 "sheet": I('<rect x="5" y="4" width="22" height="24" rx="2.5"/><path d="M5 11h22M5 18h22M13 4v24"/>'),
 "plug": I('<path d="M11 4v7M21 4v7M7 11h18v5a9 9 0 0 1-18 0z"/><path d="M16 25v4"/>'),
 "chart": I('<path d="M4 27h24"/><path d="M7 21l6-6 5 4 9-10"/><path d="M22 9h5v5"/>'),
 "loop": I('<path d="M26 12A10 10 0 0 0 8 9L5 12M6 20a10 10 0 0 0 18 3l3-3"/><path d="M5 6v6h6M27 26v-6h-6"/>'),
 "wa": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.7-.8-2-.9-.3-.1-.5-.1-.7.1-.2.3-.8.9-.9 1.1-.2.2-.3.2-.6.1-.3-.1-1.2-.5-2.3-1.4-.9-.8-1.4-1.7-1.6-2-.2-.3 0-.5.1-.6l.4-.5c.1-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.7-.7 2-1.4.2-.7.2-1.3.2-1.4-.1-.1-.3-.2-.6-.3zM12 21.8c-1.8 0-3.5-.5-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4c-1-1.6-1.5-3.4-1.5-5.2 0-5.4 4.4-9.8 9.8-9.8 2.6 0 5.1 1 6.9 2.9 1.8 1.8 2.9 4.3 2.9 6.9 0 5.4-4.4 9.8-9.8 9.8zm8.4-18.2C18.1 1.3 15.1.1 12 .1 5.5.1.1 5.5.1 12c0 2.1.5 4.1 1.6 5.9L0 24l6.3-1.7c1.7.9 3.7 1.4 5.7 1.4 6.5 0 11.9-5.3 11.9-11.9 0-3.2-1.2-6.2-3.5-8.2z"/></svg>',
}

# ====== SERVICES ======
SERVICES = [
 dict(id="websites", ico="web", name="Business websites", short="Fast, mobile-first sites that bring enquiries",
  who="Clinics, coaching institutes, builders, showrooms, manufacturers and service businesses that need customers to find them and call.",
  intro="A business website has one job: turn a visitor into a phone call, a WhatsApp message or a form enquiry. We plan every page around that. Pages load in under two seconds on a 4G phone, every enquiry lands in your inbox and on WhatsApp, and you can edit the text and photos yourself.",
  includes=["Page planning and copy written around what your customers search for", "Custom design in your brand colours, no templates", "Mobile-first layout tested on real Android phones", "Enquiry forms, click-to-call and WhatsApp chat buttons", "Google Business Profile, Search Console and Analytics setup", "Basic on-page SEO: titles, descriptions, schema and sitemap", "SSL, domain and hosting set up and handed over to you", "Training video so your team can update content"],
  grid=[("Landing pages", "One focused page for an ad campaign or a single product"), ("Company websites", "5 to 25 pages with services, about, gallery and contact"), ("Redesigns", "Old, slow site rebuilt without losing your Google rankings"), ("Multilingual", "Hindi and English versions of the same site")],
  timeline="2 to 4 weeks", engagement="Fixed price", tech=["Next.js", "React", "Laravel", "WordPress (on request)", "Tailwind CSS"]),
 dict(id="ecommerce", ico="cart", name="E-commerce stores", short="Online stores with UPI, COD and shipping built in",
  who="Retailers, D2C brands, wholesalers and restaurants that want to take orders and payments online.",
  intro="We build online stores that work the way Indian customers buy: UPI and cards through Razorpay or Cashfree, cash on delivery with OTP confirmation, GST invoices, and order updates on WhatsApp. Stock, orders and payouts are managed from one admin panel your staff can learn in an afternoon.",
  includes=["Product catalogue with variants, sizes and stock tracking", "Payment gateway integration: UPI, cards, net banking, wallets", "Cash on delivery with OTP verification to cut fake orders", "Shipping integration with Shiprocket or Delhivery", "Automatic GST invoices and order emails", "Order, shipping and delivery updates on WhatsApp", "Coupons, offers and abandoned cart reminders", "Sales reports and stock alerts in the admin panel"],
  grid=[("Single-brand stores", "Your own store instead of only selling on marketplaces"), ("B2B ordering", "Price lists and bulk ordering for dealers and retailers"), ("Food ordering", "Online menu, table QR and delivery orders for restaurants"), ("Shopify builds", "Custom Shopify themes and apps when that suits you better")],
  timeline="4 to 8 weeks", engagement="Fixed price + optional support", tech=["Next.js", "Node.js", "PostgreSQL", "Razorpay", "Shiprocket", "Shopify"]),
 dict(id="web-apps", ico="app", name="Custom web apps and SaaS", short="Portals, dashboards and products built to your process",
  who="Businesses with a process that spreadsheets can't handle anymore, and founders building a software product.",
  intro="When off-the-shelf software forces you to change how you work, we build software that fits instead. Student portals, booking systems, vendor dashboards, multi-tenant SaaS products with subscriptions: designed with you, built in short cycles, and shown to you every week so nothing is a surprise at launch.",
  includes=["Discovery workshop to map users, roles and workflows", "Clickable prototype before development begins", "Role-based logins for admins, staff and customers", "Payments, subscriptions and invoicing", "Integrations with WhatsApp, SMS, email, Tally and Google Sheets", "Automated tests and a staging server for safe updates", "Cloud deployment with backups and monitoring", "Full source code and documentation handed to you"],
  grid=[("Customer portals", "Logins where your customers track orders, bookings or results"), ("Booking systems", "Appointments, slots, reminders and online payment"), ("SaaS products", "Multi-tenant apps with plans, billing and admin"), ("Internal tools", "Dashboards and approval flows for your team")],
  timeline="6 to 16 weeks, released in stages", engagement="Milestone-based", tech=["React", "Next.js", "Node.js", "Laravel", "Python", "PostgreSQL", "Redis", "Docker", "AWS"]),
 dict(id="erp-crm", ico="erp", name="ERP and CRM software", short="Leads, billing, stock and staff in one system",
  who="Growing businesses running sales, inventory, billing or HR on registers, Excel sheets and WhatsApp groups.",
  intro="We build ERP and CRM systems around how your business already works. Leads from your website, Justdial and Instagram land in one pipeline. Billing is GST-ready. Stock updates itself when you sell. Staff see only what they need. We run our own studio on a CRM we built ourselves, so we know what actually gets used every day.",
  includes=["Lead capture from website, Justdial, IndiaMART, Facebook and WhatsApp", "Sales pipeline with follow-up reminders and staff assignment", "GST billing, quotations and payment tracking", "Inventory with multiple godowns, batches and low-stock alerts", "Staff attendance, tasks and role-based access", "Owner dashboard with daily sales, collections and dues", "Data import from Excel and Tally export", "Works on phone and desktop, with daily backups"],
  grid=[("Sales CRM", "Never lose an enquiry or forget a follow-up again"), ("Billing and inventory", "GST invoices, stock and dues in one place"), ("Institute ERP", "Admissions, fees, attendance and parent updates"), ("Field team apps", "Visit logs, orders and locations for sales staff")],
  timeline="6 to 12 weeks", engagement="Milestone-based + annual support", tech=["Laravel", "Node.js", "React", "PostgreSQL", "WhatsApp Cloud API"]),
 dict(id="seo", ico="seo", name="SEO and local search", short="Rank in Google and Maps for searches that sell",
  who="Businesses that want customers searching on Google and Google Maps in Lucknow and nearby cities to find them first.",
  intro="We focus on searches that bring paying customers, like 'dentist in Gomti Nagar' or 'GST billing software Lucknow', not on vanity rankings. Work starts with a technical audit, then fixes, content and local listings. You get a plain-language monthly report showing calls, enquiries and rankings, so you can see what the money is doing.",
  includes=["Technical audit: speed, indexing, broken links, Core Web Vitals", "Keyword research around buyer intent in your city", "On-page optimisation of titles, headings, content and schema", "Google Business Profile optimisation, posts and review strategy", "Local citations and directory listings with consistent details", "Service and area pages written for search", "Backlinks from relevant, real Indian websites", "Monthly report on calls, enquiries, rankings and traffic"],
  grid=[("Local SEO", "Top positions in Google Maps for your area"), ("Website SEO", "Rankings for your main services across the city"), ("E-commerce SEO", "Product and category pages that rank and sell"), ("Audit only", "A detailed report your own team can act on")],
  timeline="First results in 3 to 6 months", engagement="Monthly retainer", tech=["Search Console", "GA4", "Ahrefs", "Screaming Frog", "Schema.org"]),
 dict(id="automation", ico="bot", name="WhatsApp and business automation", short="Bots and workflows that do the repetitive work",
  who="Teams that spend hours copying data, sending the same messages and chasing payments by hand.",
  intro="Using the official WhatsApp Business API, we build chatbots that answer common questions, take bookings, send reminders and collect payments. Behind them, automations connect your website, CRM, sheets and email so data moves on its own. Your staff spend their time on customers instead of copy-paste.",
  includes=["WhatsApp Business API setup and template approval", "Chatbots for FAQs, bookings, lead qualification and support", "Broadcast campaigns to opted-in customers", "Payment reminders and links sent automatically", "Website and ad leads sent to CRM and WhatsApp instantly", "Google Sheets, email and SMS automations", "Hand-off from bot to a human agent when needed", "Reports on messages, replies and conversions"],
  grid=[("Lead bots", "Qualify enquiries 24×7 and pass hot leads to sales"), ("Booking bots", "Slots, confirmations and reminders on WhatsApp"), ("Payment follow-ups", "Automatic dues reminders with payment links"), ("Workflow automation", "Forms → CRM → sheets → email, without manual entry")],
  timeline="1 to 4 weeks", engagement="Setup + monthly plan", tech=["WhatsApp Cloud API", "Node.js", "Webhooks", "Google Sheets API", "n8n"]),
 dict(id="design", ico="design", name="UI/UX design", short="Interfaces people understand on the first try",
  who="Founders and companies building a new product, or fixing one that users find confusing.",
  intro="Good design is the reason people finish a signup, complete a purchase or use a dashboard every day. We research how your users think, map their journeys, and design every screen in Figma with a reusable component system, so development is faster and the product stays consistent as it grows.",
  includes=["User interviews and competitor review", "User journeys and information architecture", "Wireframes for every key flow", "High-fidelity screens for mobile and desktop", "Clickable Figma prototype for testing", "Design system: colours, type, components, states", "Brand-ready icons and illustrations", "Developer handover with specs and assets"],
  grid=[("Product design", "Web and mobile apps from first sketch to final screens"), ("UX audit", "Find and fix where users drop off"), ("Design systems", "One component library for all your products"), ("Dashboards", "Data-heavy screens that stay readable")],
  timeline="2 to 6 weeks", engagement="Fixed price", tech=["Figma", "FigJam", "Design tokens"]),
 dict(id="care", ico="shield", name="Hosting, maintenance and security", short="Your site kept fast, safe and online",
  who="Any business whose website or software needs to stay online, updated and secure without hiring an in-house developer.",
  intro="Launch is the start, not the end. Our care plans cover hosting, daily backups, security updates, uptime monitoring and small changes every month. If something breaks, you message one WhatsApp number and a developer who knows your project picks it up.",
  includes=["Managed cloud hosting with SSL", "Daily backups with tested restores", "Security patches and malware scanning", "Uptime monitoring with instant alerts", "Monthly speed and health check", "Small content and design changes every month", "Domain and email renewals handled on time", "Priority support on WhatsApp"],
  grid=[("Care plans", "Monthly maintenance for websites and stores"), ("Takeovers", "We take over sites built by other agencies"), ("Hacked site recovery", "Clean-up, hardening and restoring from backup"), ("Cloud setup", "AWS and VPS setup, scaling and cost review")],
  timeline="Ongoing", engagement="Monthly or yearly plan", tech=["AWS", "Cloudflare", "Docker", "Linux", "UptimeRobot"]),
]

# hologram key for each service (see public/js/holo.js)
HOLO = {"websites": "websites", "ecommerce": "ecommerce", "web-apps": "web-apps", "erp-crm": "erp-crm", "seo": "seo", "automation": "automation", "design": "design", "care": "care"}

SERVICE_FAQ = {
 "websites": [("Can I update the website myself?", "Yes. Text, photos and blog posts can be edited from a simple admin panel, and you get a short training video. Bigger changes we can do for you."),
              ("Will the website work well on phones?", "We design for phones first, because most of your visitors arrive on one. Every page is tested on real Android phones before launch.")],
 "ecommerce": [("Which payment methods can my store accept?", "UPI, cards, net banking and wallets through Razorpay or Cashfree, plus cash on delivery with OTP confirmation if you want it."),
               ("Can I manage orders from my phone?", "Yes. The admin panel works on mobile, and new orders can also be sent to you on WhatsApp.")],
 "web-apps": [("Do I need a full specification before we start?", "No. We start with a discovery workshop and a clickable prototype, so the scope becomes clear before any code is written."),
              ("Who owns the code?", "You do. Full source code, documentation and all accounts are handed over once the project is paid for.")],
 "erp-crm": [("Can you move our data from Excel or Tally?", "Yes. We import your existing customers, products and balances from Excel, and can export to Tally for your accountant."),
             ("Will my staff be able to use it?", "We design around how your team already works and train them on site or on a call. Each person sees only what they need.")],
 "seo": [("Do you guarantee a #1 ranking?", "No honest agency can guarantee a position on Google. We commit to the work, show it to you every month, and report calls, enquiries and rankings so you can judge the results."),
         ("How long until I see results?", "Technical fixes help right away. Stable rankings usually take 3 to 6 months, depending on how competitive your searches are.")],
 "automation": [("Is this the official WhatsApp API?", "Yes. We use the official WhatsApp Business API, so your number stays safe and messages use approved templates."),
                ("Can a real person take over from the bot?", "Yes. Any conversation can be handed to a staff member when the bot can't help or the customer asks for a person.")],
 "design": [("Can you design without building?", "Yes. We can deliver Figma designs and a design system for your own developers, with a clean handover."),
            ("How many revisions are included?", "Each stage has review rounds built in, and you approve the designs before development starts.")],
 "care": [("Can you take over a site built by someone else?", "Yes. We review the site first, fix what's urgent, and then look after it on a monthly plan."),
          ("What happens if my site goes down?", "Uptime monitoring alerts us right away. You also have one WhatsApp number where a developer who knows your project picks it up.")],
}

STEPS = [("Discovery call", "We learn your business, customers and goals, and tell you honestly what will and won't help.", "Day 1"),
         ("Proposal and plan", "A written scope, fixed price or milestones, timeline and the exact list of what you'll receive.", "2–3 days"),
         ("Design", "You see real screens of your project before a line of code is written, and approve them.", "1–2 weeks"),
         ("Build and review", "We build in short cycles and share a working preview link every week for your feedback.", "2–10 weeks"),
         ("Launch and care", "Go-live, training for your team, and support afterwards so nothing is left half-done.", "Ongoing")]

FAQS = [("How much does a website cost?", "It depends on the number of pages, features and content. A business website is usually a fixed price agreed before we start, and a larger project is split into milestones. After a short call we send a written quote with the exact scope, so you know the full cost upfront."),
        ("How long will my project take?", "A business website takes about 2 to 4 weeks, an online store 4 to 8 weeks, and custom software 6 to 16 weeks depending on scope. The timeline is written into the proposal, and you'll see progress every week."),
        ("Will I own the website and the code?", "Yes. Once the project is paid for, the domain, hosting accounts, source code and content are yours. We hand over all logins and documentation."),
        ("Can you redesign my existing website without losing Google rankings?", "Yes. We map your old URLs to the new ones, keep the content that ranks, and set up redirects so your search traffic carries over."),
        ("Do you work with businesses outside Lucknow?", "Yes. Our office is on Sitapur Road in Lucknow, and we work with clients across India over calls, WhatsApp and shared preview links."),
        ("What happens after the website goes live?", "Every project includes a support period after launch. After that you can choose a care plan for hosting, backups, security updates and monthly changes, or manage it yourself."),
        ("How long does SEO take to show results?", "Technical fixes help right away, but stable rankings usually take 3 to 6 months depending on competition. We report calls, enquiries and rankings every month so you can track progress.")]

INDUSTRIES = [("Clinics and hospitals", "Appointment booking, doctor profiles, WhatsApp reminders and local SEO."), ("Coaching and schools", "Admissions, fee collection, student portals and parent updates."),
              ("Real estate and builders", "Project sites, lead capture from portals and a sales CRM for site visits."), ("Retail and showrooms", "Online catalogues, stores, billing and stock in one system."),
              ("Restaurants and cafés", "Online ordering, table QR menus and Google Maps visibility."), ("Manufacturers and traders", "Dealer ordering portals, GST billing, inventory and ERP."),
              ("Professionals", "Websites for CAs, lawyers and consultants that bring the right clients."), ("Startups", "MVPs and SaaS products designed and built to launch fast.")]

PROMISES = [("handshake", "One team, end to end", "Design, code, hosting and SEO under one roof. One WhatsApp number for everything."),
            ("rupee", "Written scope and price", "You know the full cost and the exact deliverables before work starts."),
            ("clock", "A preview every week", "A working link every week, so you watch your project take shape."),
            ("shield", "You own everything", "Code, domain, hosting and accounts are handed over to you.")]

ARROW = '<svg class="arr" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
WA_ICO = IC["wa"].replace('<svg ', '<svg class="wa-ico" ', 1)
N = len(SERVICES)
num = lambda i: f"{i + 1:02d}"

# ====== LAYOUT ======
MARK_DEFS = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true">
 <defs>
  <linearGradient id="g-bronze" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7A3E1C"/><stop offset=".55" stop-color="#3A1E10"/><stop offset="1" stop-color="#22120A"/></linearGradient>
  <linearGradient id="g-orange" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#C9601A"/><stop offset=".5" stop-color="#F38028"/><stop offset="1" stop-color="#FFC27A"/></linearGradient>
  <linearGradient id="g-ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#C77A45"/><stop offset="1" stop-color="#6E3A1C"/></linearGradient>
  <symbol id="mark" viewBox="0 0 120 110">
   <g class="m-globe" fill="none" stroke="url(#g-ring)" stroke-width="3.2" stroke-linecap="round">
    <circle cx="60" cy="58" r="46" pathLength="1"/>
    <ellipse cx="60" cy="58" rx="20" ry="46" pathLength="1"/>
    <ellipse cx="60" cy="58" rx="36" ry="46" pathLength="1"/>
    <path d="M60 12v92M14 58h92M21 35h78M21 81h78" pathLength="1"/>
   </g>
   <g class="m-w" stroke-linejoin="round" stroke-linecap="round" fill="none">
    <path class="m-w-out" d="M15 33 37 90 58 53" stroke="#F38028" stroke-width="20" pathLength="1"/>
    <path class="m-w-out" d="M58 53 77 89 101 30" stroke="#F38028" stroke-width="20" pathLength="1"/>
    <path class="m-w-in" d="M15 33 37 90 58 53" stroke="url(#g-bronze)" stroke-width="13" pathLength="1"/>
    <path class="m-w-in" d="M58 53 77 89 101 30" stroke="url(#g-orange)" stroke-width="13" pathLength="1"/>
   </g>
   <path class="m-arrow" d="M110 6 113.5 35.5 88 24Z" fill="url(#g-orange)" stroke="#FFB061" stroke-width="2" stroke-linejoin="round"/>
  </symbol>
 </defs>
</svg>'''

NAV = [("/services/", "Services", "services"), ("/whatsapp-api", "WhatsApp API", "wa"), ("/work/", "Work", "work"), ("/about", "About", "about"), ("/pricing", "Pricing", "pricing"), ("/audit", "Free audit", "audit"), ("/contact", "Contact", "contact")]

def head(title, desc, path, intro=False):
    pre = ("try{if(sessionStorage.getItem('wwi-pt')){c.add('pt-enter','no-intro');sessionStorage.removeItem('wwi-pt')}"
           "else if(sessionStorage.getItem('wwi-intro')||matchMedia('(prefers-reduced-motion: reduce)').matches)c.add('no-intro')}catch(e){}") if intro else \
          "c.add('no-intro');try{if(sessionStorage.getItem('wwi-pt')){c.add('pt-enter');sessionStorage.removeItem('wwi-pt')}}catch(e){}"
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#FBF8F4">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{SITE}/img/og.jpg"><meta property="og:url" content="{SITE}{path}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/main.css">
<script>(function(){{var c=document.documentElement.classList;c.add('js');{pre}}})();</script>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"ProfessionalService","name":"Web Works India","url":"{SITE}","telephone":"+91{WHATSAPP}","image":"{SITE}/img/og.jpg","address":{{"@type":"PostalAddress","streetAddress":"{ADDRESS[0]}, {ADDRESS[1]}, Sitapur Road","addressLocality":"Lucknow","postalCode":"226021","addressRegion":"Uttar Pradesh","addressCountry":"IN"}},"areaServed":"Lucknow","description":"{esc(desc)}"}}</script>
</head>
<body>
{MARK_DEFS}
<div id="progress" aria-hidden="true"></div>
'''

def brand(id_=""):
    i = f' id="{id_}"' if id_ else ""
    return f'<a class="brand"{i} href="/" aria-label="Web Works India, home"><svg class="brand-mark"><use href="#mark"/></svg><span class="brand-word"><b>Web Works</b><small>India</small></span></a>'

def header(active=""):
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if k == active else ""}>{t}</a>' for h, t, k in NAV)
    mlinks = "".join(f'<a href="{h}"{" aria-current=\"page\"" if k == active else ""}><span>{i + 1:02d}</span>{t}</a>' for i, (h, t, k) in enumerate(NAV))
    return f'''<header class="head" id="head">
 <div class="wrap head-in">
  {brand("brand")}
  <nav class="nav" aria-label="Main">{links}</nav>
  <div class="head-cta">
   <a class="btn btn--ghost btn--sm hide-sm" href="{wa("Hello Web Works India")}" target="_blank" rel="noopener">{WA_ICO}WhatsApp</a>
   <a class="btn btn--sm" href="/contact" data-magnetic>Start a project</a>
   <button class="burger" id="burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="menu"><i></i><i></i></button>
  </div>
 </div>
</header>
<div class="menu" id="menu" hidden>
 <nav class="menu-links" aria-label="Mobile">{mlinks}</nav>
 <div class="menu-foot">
  <a class="btn btn--wa" href="{wa("Hello Web Works India")}" target="_blank" rel="noopener">{WA_ICO}WhatsApp {pretty(WHATSAPP)}</a>
  <p>{ADDRESS[0]}, {ADDRESS[2]}</p>
 </div>
</div>
'''

def footer(scripts=""):
    sv = "".join(f'<li><a href="/services/{s["id"]}">{s["name"]}</a></li>' for s in SERVICES)
    mail = f'<li><a href="mailto:{EMAIL}">{EMAIL}</a></li>' if EMAIL else ""
    return f'''<footer class="foot">
 <div class="wrap">
  <div class="foot-grid">
   <div>{brand()}<p>Websites, software, SEO and automation for businesses in Lucknow and across India. Designed and built in-house.</p>
    <a class="btn btn--wa btn--sm" style="margin-top:22px" href="{wa("Hello Web Works India, I'd like to discuss a project.")}" target="_blank" rel="noopener">{WA_ICO}Chat on WhatsApp</a></div>
   <div><h4>Services</h4><ul>{sv}</ul></div>
   <div><h4>Studio</h4><ul><li><a href="/whatsapp-api">WhatsApp Business API</a></li><li><a href="/work/">Work</a></li><li><a href="/about">About</a></li><li><a href="/pricing">Pricing</a></li><li><a href="/about#process">How we work</a></li><li><a href="/audit">Free website audit</a></li><li><a href="/contact">Contact</a></li><li><a href="/privacy-policy">Privacy policy</a></li><li><a href="/crm/">Team login</a></li></ul></div>
   <div><h4>Visit</h4><ul><li class="muted">{"<br>".join(ADDRESS)}</li><li><a href="https://www.google.com/maps/search/?api=1&query={MAP_Q}" target="_blank" rel="noopener">Open in Google Maps</a></li><li><a href="{wa("Hello Web Works India")}" target="_blank" rel="noopener">WhatsApp {pretty(WHATSAPP)}</a></li>{mail}</ul></div>
  </div>
  <div class="foot-word" aria-hidden="true">Web Works</div>
  <div class="foot-base"><span>© <span data-year>2026</span> Web Works India, Lucknow</span><span>26.85°N 80.95°E · Built in-house</span></div>
 </div>
</footer>
<a class="wa-float" href="{wa("Hello Web Works India, I'd like to discuss a project.")}" target="_blank" rel="noopener" aria-label="Chat on WhatsApp">{IC["wa"]}</a>
<div class="cursor" id="cursor" aria-hidden="true"><i></i><span></span></div>
<div class="pt" id="pt" aria-hidden="true"><div class="pt-in"><svg><use href="#mark"/></svg><span class="pt-label"></span></div></div>
<script src="/vendor/lenis.min.js"></script>
<script src="/js/main.js"></script>
{scripts}
</body>
</html>
'''

HOLO_JS = '<script type="module" src="/js/holo.js"></script>'

def page(path_file, title, desc, url, active, body, scripts="", intro_html=""):
    os.makedirs(os.path.dirname(path_file) or ".", exist_ok=True)
    out = head(title, desc, url, intro=bool(intro_html)) + intro_html + header(active) + f'<main id="main">{body}</main>' + footer(scripts)
    open(path_file, "w", encoding="utf-8").write(out)
    return url

# ====== SHARED BLOCKS ======
def holo(key, cls="holo", host=False):
    s = next((x for x in SERVICES if x["id"] == key), SERVICES[0])
    return f'<div class="{cls}" data-holo="{HOLO.get(key, key)}">{IC[s["ico"]]}</div>'

def sec_head(label, title, lede="", center=False):
    lp = f'<p class="lede" data-rv>{lede}</p>' if lede else ""
    return f'<div class="sec-head{" sec-head--c" if center else ""}"><div><span class="label" data-scramble>{label}</span><h2 class="h2 split">{title}</h2></div>{lp}</div>'

def faq_block(items):
    return '<div class="faq" data-stagger>' + "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in items) + "</div>"

def steps_block():
    return '<ol class="steps">' + "".join(f'<li><span class="dot">{i + 1:02d}</span><div><h3>{a}</h3><p>{b}</p></div><span class="time">{c}</span></li>' for i, (a, b, c) in enumerate(STEPS)) + '</ol>'

def enquiry_form(kind="project", preset=""):
    opts = "".join(f"<option{' selected' if s['name'] == preset else ''}>{s['name']}</option>" for s in SERVICES) + "<option>Not sure yet</option>"
    if kind == "audit":
        fields = '''
   <div class="field"><label for="a-name">Your name</label><input id="a-name" name="name" required autocomplete="name"></div>
   <div class="field"><label for="a-phone">WhatsApp number</label><input id="a-phone" name="phone" type="tel" inputmode="tel" required autocomplete="tel" placeholder="10-digit mobile"></div>
   <div class="field full"><label for="a-site">Website address</label><input id="a-site" name="website" required placeholder="e.g. www.yourbusiness.in" inputmode="url"></div>
   <div class="field full"><label for="a-msg">What worries you about the site? <small>(optional)</small></label><textarea id="a-msg" name="message" placeholder="e.g. Not getting enquiries, slow on mobile, not on Google"></textarea></div>'''
        btn, note = "Request my free audit", "A developer reviews your site by hand. You'll get the report on WhatsApp within 2 working days."
    else:
        fields = f'''
   <div class="field"><label for="p-name">Your name</label><input id="p-name" name="name" required autocomplete="name"></div>
   <div class="field"><label for="p-phone">WhatsApp number</label><input id="p-phone" name="phone" type="tel" inputmode="tel" required autocomplete="tel" placeholder="10-digit mobile"></div>
   <div class="field"><label for="p-co">Business name <small>(optional)</small></label><input id="p-co" name="company" autocomplete="organization"></div>
   <div class="field"><label for="p-email">Email <small>(optional)</small></label><input id="p-email" name="email" type="email" autocomplete="email"></div>
   <div class="field"><label for="p-svc">What do you need?</label><select id="p-svc" name="service">{opts}</select></div>
   <div class="field"><label for="p-bud">Budget</label><select id="p-bud" name="budget"><option>Not decided</option><option>Under ₹50,000</option><option>₹50,000 to ₹1.5 lakh</option><option>₹1.5 to ₹5 lakh</option><option>Above ₹5 lakh</option></select></div>
   <div class="field full"><label for="p-msg">Tell us about the project</label><textarea id="p-msg" name="message" placeholder="What you do, what you want to build, and when you'd like to launch"></textarea></div>'''
        btn, note = "Send enquiry", "We reply within one working day, usually much sooner."
    return f'''<form class="form" data-enquiry="{kind}" novalidate>
   <div class="hp" aria-hidden="true"><label>Company site <input name="company_site" tabindex="-1" autocomplete="off"></label></div>{fields}
   <div class="full form-foot"><p class="fine">{note}</p><button class="btn" type="submit" data-magnetic>{btn} {ARROW}</button></div>
  </form>
  <div class="done" hidden><div class="tick"><svg viewBox="0 0 32 32"><path d="m7 16 6 6 12-13"/></svg></div><h3>Thanks, it's with our team.</h3><p>We'll WhatsApp you on the number you shared. Need us sooner? Message {pretty(WHATSAPP)}.</p><button class="btn btn--ghost" type="button" data-again>Send another</button></div>'''

def mega(title, lede, primary=("Start a project", "/contact")):
    return f'''<section class="mega"><div class="wrap">
 <span class="label" data-scramble>Let's talk</span>
 <h2 class="split" style="margin-top:24px">{title}</h2>
 <p class="lede" data-rv>{lede}</p>
 <div class="actions" data-rv><a class="btn btn--lg" href="{primary[1]}" data-magnetic>{primary[0]} {ARROW}</a><a class="btn btn--wa btn--lg" href="{wa("Hello Web Works India, I'd like to discuss a project.")}" target="_blank" rel="noopener" data-magnetic>{WA_ICO}WhatsApp us</a></div>
</div></section>'''

def crm_mock():
    return '''<div class="mock" data-tilt aria-hidden="true">
  <div class="mock-top"><i></i><i></i><i></i><span>crm.webworksindia.in</span></div>
  <div class="mock-body">
   <div class="mock-side"><span>Dashboard</span><span class="on">Leads</span><span>Follow-ups</span><span>Clients</span><span>Projects</span><span>Payments</span></div>
   <div class="mock-main">
    <div class="mock-kpis"><div><b>38</b><span>Leads this month</span></div><div><b>₹6.4L</b><span>Open pipeline</span></div><div><b>7</b><span>Follow-ups today</span></div></div>
    <div class="mock-board">
     <div class="mock-col"><span>New · 9</span><div class="mock-card hot"><b>Sana Dental</b><small>Clinic website</small></div><div class="mock-card"><b>Mehra Classes</b><small>Student portal</small></div><div class="mock-card"><b>Aarav Foods</b><small>Online ordering</small></div></div>
     <div class="mock-col"><span>Contacted · 6</span><div class="mock-card"><b>Gupta Steels</b><small>Dealer ERP</small></div><div class="mock-card"><b>Nidhi Jain</b><small>WhatsApp bot</small></div></div>
     <div class="mock-col"><span>Proposal · 4</span><div class="mock-card hot"><b>Rohit Agarwal</b><small>E-commerce</small></div><div class="mock-card"><b>Shree Realty</b><small>Sales CRM</small></div></div>
     <div class="mock-col"><span>Won · 3</span><div class="mock-card"><b>Lumina Clinic</b><small>Website + SEO</small></div></div>
    </div>
   </div>
  </div>
 </div>
 <p class="mock-note">Our in-house CRM · sample data shown</p>'''

# ====== WHATSAPP API (Web Works Connect) ======
WA_FEATURES = [
 ("inbox", "One inbox for the team", "Every chat in one place with photos, files and voice notes. Assign chats, add notes and saved replies, and see the 24-hour window."),
 ("tpl", "Templates, approved", "Write templates with buttons, media and variables, send them to Meta for approval, and see the result arrive by itself."),
 ("mega", "Broadcast campaigns", "Send to a tag, everyone or a CSV list, schedule it, and watch sent, delivered, read and replied live. Failed messages can be retried."),
 ("spark", "AI agent on WhatsApp", "Answers customers day and night in Hindi, English or Hinglish from your details, PDFs and rate cards, and hands over to your team when needed."),
 ("bot", "Auto-replies and keywords", "Welcome and away messages, keyword replies, and STOP or \"band karo\" opt-outs handled automatically."),
 ("tag", "Contacts, tags and fields", "Import from CSV, tag in bulk, filter by any field, and see one person's messages, campaigns and replies together."),
 ("qr", "Tracked links and QR codes", "Know which poster, ad or page started a chat. People who come through a link are tagged on the way in."),
 ("sheet", "Google Sheets sync", "New rows in a shared sheet become contacts every hour, with a tag, and extra columns become fields."),
 ("plug", "API and webhooks", "Send messages and add contacts from your own software, and receive every incoming message at your URL, signed."),
 ("chart", "Spend and delivery reports", "This month's paid and free messages by category, straight from Meta's counts, with a CSV of every campaign."),
 ("team", "Team logins and many numbers", "Admin and agent logins, and several WhatsApp numbers in one place, each with its own settings."),
 ("shield", "Nothing gets lost", "Every message is saved before Meta gets its OK, and photos and documents are kept after Meta deletes them at 30 days."),
]

# What the THT WhatsApp number does with the CRM (from the live bot <-> THT Pro integration)
ECO_IN = ["A parent asks for a tutor", "A teacher wants to join", "Someone gives a missed call", "A template button is tapped", "Demo class feedback", "“Band karo”"]
ECO_OUT = ["Enquiry on a counsellor's desk", "Tutor lead for the tutor team", "Live status sent back to the parent", "Feedback and notes on the job", "Re-asked next month, automatically", "Opt-out saved in the CRM"]
ECO_LINKS = [
 ("New requirement", "A parent's class, subject, board and area from the chat become an enquiry in the CRM, and a counsellor is pinged."),
 ("Join as a tutor", "A new teacher becomes a tutor lead for the tutor team. A teacher who is already registered gets a login nudge instead."),
 ("Where's my tutor?", "Parents ask about their requirement and the bot answers with the live status from the CRM."),
 ("Interested in a job", "A tutor's interest in a tuition job is recorded against that job."),
 ("Demo feedback", "Parents and tutors give feedback after the demo class, and it is saved with notes on the job."),
 ("Change or rate a tutor", "Requests to change a tutor and ratings go straight to the team that handles them."),
 ("Teacher check-ins", "Regular check-ins with teachers, and a teacher who stops is marked in the CRM."),
 ("Missed calls", "A missed call on the business number turns into a lead, so nobody is lost."),
 ("Talk to a counsellor", "Anyone can ask for a person. The chat is handed over and a summary is saved in the CRM."),
 ("“Maybe later”", "A parent who is not ready yet is asked again about a month later, without anyone remembering to do it."),
 ("Opt-outs", "“Stop” or “band karo” is synced to the CRM, so that number is never messaged again."),
 ("Delivery status", "Sent, delivered and read for every message flows back into the CRM."),
]

def wa_phone(extra=""):
    return f'''<div class="wa-stage{extra}" aria-hidden="true">
  <div class="wa-phone">
   <div class="wa-top"><span class="wa-av">TH</span><div><b>The Home Tuitions</b><small>online</small></div></div>
   <div class="wa-chat">
    <div class="bub in">Hi, Class 9 maths ke liye home tutor chahiye, Gomti Nagar<i>5:02 pm</i></div>
    <div class="bub out">Namaste! Board kaunsa hai, aur class kis time chahiye?<i>5:02 pm</i></div>
    <div class="bub in">CBSE, shaam 5 baje ke baad<i>5:03 pm</i></div>
    <div class="bub out">Done! Aapki requirement save ho gayi. Counsellor aapko jald call karenge.<i>5:03 pm</i><span class="wa-btns"><span>Talk to counsellor</span><span>Fees kitni hogi?</span></span></div>
   </div>
   <div class="wa-input"><span>Message</span><i></i></div>
  </div>
  <div class="crm-pop">
   <span class="crm-pop-k"><i></i>New enquiry · CRM</span>
   <b>Class 9 · Maths · CBSE</b>
   <small>Gomti Nagar · after 5 pm · from WhatsApp</small>
   <span class="crm-pop-who">Assigned to a counsellor</span>
  </div>
 </div>'''

def eco_block(label="Live example · The Home Tuitions", grid=True):
    ins = "".join(f'<li>{x}</li>' for x in ECO_IN)
    outs = "".join(f'<li>{x}</li>' for x in ECO_OUT)
    links = "".join(f'<div class="tile spot eco-tile"><span class="eco-k">WhatsApp ⇄ CRM</span><h3>{a}</h3><p>{b}</p></div>' for a, b in ECO_LINKS)
    hd = "" if not label else sec_head(label, "One WhatsApp number. Every message lands in the CRM.",
                  "The Home Tuitions runs its whole tutor business on WhatsApp. Parents, tutors and the office team talk on one business number, and the WhatsApp Business API is wired straight into the THT Pro CRM we built, so every chat updates the right record without anyone copying it.")
    return f'''{hd}
 <div class="eco" data-rv>
  <ul class="eco-col eco-in">{ins}</ul>
  <div class="eco-hub">
   <div class="eco-node eco-wa">{IC["wa"]}<b>WhatsApp Business API</b><small>one official number</small></div>
   <div class="eco-wire"><i></i><i></i></div>
   <div class="eco-node eco-crm">{IC["erp"]}<b>THT Pro CRM</b><small>parents · tutors · jobs · team</small></div>
  </div>
  <ul class="eco-col eco-out">{outs}</ul>
 </div>
 {f'<div class="grid-4 eco-grid" data-stagger>{links}</div>' if grid else ""}'''

# ====== PAGES ======
WHY = [("Price", "A written fixed price or milestones, agreed before work starts", "A rough quote that grows halfway through"),
       ("Progress", "A working preview link every week", "Weeks of silence after the advance is paid"),
       ("Ownership", "Code, domain, hosting and accounts in your name", "Everything locked inside the agency's accounts"),
       ("Team", "One team for design, code, hosting and SEO", "A chain of freelancers and sub-contractors"),
       ("Support", "One WhatsApp number to a developer who knows your project", "Ticket queues and a new person every time"),
       ("Reporting", "Monthly report on calls, enquiries and rankings", "Traffic charts that don't connect to sales")]

CLIENT_LOGOS = [("gotripa", "GoTripA", "gotripa"), ("thtpro", "The Home Tuitions", "thehometuitions-com"), ("rrp", "Radhey Radhey Pandit Ji", "radheyradheypanditji"), ("cmt", "Connect My Tutor", "connectmytutor")]

def logo_strip(label="Platforms we've built"):
    tiles = "".join(f'<a class="logo-tile" href="/work/{pid}" title="{name}"><img src="/img/work/logo-{k}.webp" alt="{name}" loading="lazy" decoding="async"></a>' for k, name, pid in CLIENT_LOGOS)
    return f'<div class="logos"><span class="label">{label}</span><div class="logo-row" data-stagger>{tiles}</div></div>'

def why_table():
    rows = "".join(f'<div class="why-row" data-rv><span class="why-k">{k}</span><span class="why-us"><i class="ok"></i>{u}</span><span class="why-them"><i class="no"></i>{t}</span></div>' for k, u, t in WHY)
    return f'<div class="why"><div class="why-row why-head"><span></span><span>Web Works India</span><span>A typical agency</span></div>{rows}</div>'

def index():
    cards = "".join(f'''<a class="svc-card spot hud" href="/services/{s["id"]}" data-holo-host data-cursor="Explore">
   {holo(s["id"])}
   <div class="body"><div class="top"><span class="idx">{num(i)} / {N:02d}</span><span class="time">{s["timeline"]}</span></div>
    <h3>{s["name"]}</h3><p>{s["short"]}.</p>
    <ul>{"".join(f"<li>{x}</li>" for x in s["includes"][:3])}</ul>
    <span class="link">Explore {ARROW}</span></div>
  </a>''' for i, s in enumerate(SERVICES))
    ind = "".join(f'<div class="tile spot"><span class="idx">{num(i)}</span><h3>{a}</h3><p>{b}</p></div>' for i, (a, b) in enumerate(INDUSTRIES))
    stack = [("Frontend", [("React", ""), ("Next.js", ""), ("Tailwind CSS", ""), ("Three.js", "3D")]),
             ("Backend", [("Node.js", ""), ("Laravel", "PHP"), ("Python", ""), ("REST & webhooks", "")]),
             ("Data", [("PostgreSQL", ""), ("MySQL", ""), ("MongoDB", ""), ("Redis", "cache")]),
             ("Cloud & tools", [("AWS", ""), ("Docker", ""), ("Cloudflare", ""), ("WhatsApp Cloud API", "")])]
    stk = "".join(f'<div class="tile spot"><h3>{h}</h3><ul>{"".join(f"<li>{a} <span>{b}</span></li>" for a, b in items)}</ul></div>' for h, items in stack)
    intro = '''<div class="intro" id="intro" aria-hidden="true">
 <div class="intro-grid"></div><div class="intro-glow"></div><div class="intro-scan"></div>
 <div class="intro-corners"><i></i><i></i><i></i><i></i></div>
 <div class="intro-log" id="intro-log"></div>
 <p class="intro-tag"><span>Engineering your digital future</span></p>
 <div class="intro-foot"><span class="intro-loc">Lucknow, IN · 26.85°N 80.95°E</span><span class="intro-count"><b id="intro-num">000</b><i>%</i></span></div>
 <div class="intro-bar"><i id="intro-bar"></i></div>
 <button class="intro-skip" id="intro-skip" type="button">Skip intro</button>
</div>
'''
    body = f'''
<section class="hero" id="top">
 <div class="hero-globe" id="globe-wrap"><canvas id="globe" aria-hidden="true"></canvas><div class="globe-label" id="globe-label"><i></i>Lucknow HQ</div></div>
 <div class="hero-hud" aria-hidden="true"><span class="tl">26.85°N 80.95°E<br>Node · Lucknow-226021<br>Status · <b>Online</b></span></div>
 <div class="wrap hero-in">
  <div class="hero-copy">
   <p class="kicker rise"><i></i>Taking new projects this month</p>
   <h1 class="h-hero">
    <span class="ln"><span>Websites &amp; software</span></span>
    <span class="ln"><span>that bring your</span></span>
    <span class="ln"><span><em class="grad">business</em> real growth.</span></span>
   </h1>
   <p class="lede rise">A Lucknow tech studio that designs and builds websites, online stores, custom software and CRMs, and gets you found on Google. One team, from first idea to launch day and after.</p>
   <div class="actions rise">
    <a class="btn btn--lg" href="/contact" data-magnetic>Start a project {ARROW}</a>
    <a class="btn btn--ghost btn--lg" href="/audit" data-magnetic>Get a free website audit</a>
   </div>
  </div>
  <ul class="hero-facts rise">
   <li><b>Written scope &amp; price</b><span>Full cost before work starts</span></li>
   <li><b>Weekly previews</b><span>See it take shape as it's built</span></li>
   <li><b>You own everything</b><span>Code, domain and accounts</span></li>
  </ul>
 </div>
 <a class="scroll-cue rise" href="#services" aria-label="Scroll to services"><i></i></a>
</section>

<section class="marquee" aria-label="What we build">
 <div class="mq-track">
  <div class="mq-row">{"".join(f"<span>{s['name']}</span>" for s in SERVICES)}</div>
  <div class="mq-row" aria-hidden="true">{"".join(f"<span>{s['name']}</span>" for s in SERVICES)}</div>
 </div>
</section>

<section class="sec logos-sec"><div class="wrap">{logo_strip()}</div></section>

<section class="hs sec" id="services" data-hscroll style="padding-bottom:0">
 <div class="hs-sticky">
  <div class="wrap hs-head">
   <div><span class="label" data-scramble>[01] What we build</span><h2 class="h2 split" style="margin-top:22px">Eight services. One team.</h2></div>
   <div class="hs-meta"><span class="hs-count"><b>01</b>/ {N:02d}</span><span class="hs-bar"><i></i></span><span class="mono muted" style="font-size:.78rem">Scroll to explore →</span></div>
  </div>
  <div class="hs-track">{cards}
   <div class="svc-card svc-card--end spot hud"><span class="label">Not sure?</span><h3 style="margin-top:20px">Tell us the problem. We'll suggest the fix.</h3><p class="muted">Most clients start with one service and add the rest as they grow.</p><a class="btn" href="/contact" data-magnetic>Talk to us {ARROW}</a></div>
  </div>
 </div>
</section>

<section class="sec" id="work"><div class="wrap">
 <div class="sec-head"><div><span class="label" data-scramble>[02] Selected work</span><h2 class="h2 split" style="margin-top:22px">Live platforms, real users.</h2></div>
  <div><p class="lede" data-rv style="margin:0 0 22px">Marketplaces, booking systems and websites we've built that businesses run on every day. Hover a laptop to scroll the live site.</p><a class="btn btn--ghost" href="/work/" data-rv data-magnetic>All work {ARROW}</a></div></div>
 {work_grid()}
</div></section>

<section class="sec"><div class="wrap">
 <div class="stats" data-stagger>
  <div><b data-count="8">8</b><span>services under one roof</span></div>
  <div><b>2–4<small>wks</small></b><span>for a typical business website</span></div>
  <div><b data-count="1">1</b><span>working day to reply to every enquiry</span></div>
  <div><b data-count="100" data-suffix="%">100%</b><span>of code, domain and accounts handed to you</span></div>
 </div>
</div></section>

<section class="sec sec--alt" id="process"><div class="bg-grid"></div><div class="wrap">
 {sec_head("[03] How we work", "No guesswork. You see progress every week.", "The most common complaint about agencies is silence: a deposit is paid, then nothing for weeks. Our process is built so that never happens.")}
 {steps_block()}
</div></section>

<section class="sec" id="why"><div class="wrap">
 {sec_head("[04] Why Web Works India", "What changes when you work with us.", "The usual problems with agencies, and how we handle each one. All of it goes into the written proposal.")}
 {why_table()}
</div></section>

<section class="sec" id="crm"><div class="wrap crm">
 <div>
  <span class="label" data-scramble>[05] Our own software</span>
  <h2 class="h2 split" style="margin-top:22px">We run our studio on a CRM we built. We can build yours too.</h2>
  <p class="lede" data-rv style="margin-top:22px">Every enquiry from this website lands in our CRM within seconds, gets assigned to a person, and comes with a follow-up date. It's the same kind of system we build for clinics, builders, institutes and traders.</p>
  <ul class="feat" data-stagger>
   <li>{IC["pipe"]}<div><b>Sales pipeline</b><span>Move leads from new to won, with value and owner on every card.</span></div></li>
   <li>{IC["bell"]}<div><b>Follow-up reminders</b><span>Today's calls on top, so no enquiry goes cold.</span></div></li>
   <li>{IC["rupee"]}<div><b>Projects and payments</b><span>Advances, dues and renewals for every client in one place.</span></div></li>
   <li>{IC["team"]}<div><b>Team logins</b><span>Each person sees their leads, the owner sees everything.</span></div></li>
  </ul>
  <a class="btn" href="/services/erp-crm" data-magnetic>CRM and ERP development {ARROW}</a>
 </div>
 <div data-rv>{crm_mock()}</div>
</div></section>

<section class="sec sec--alt" id="whatsapp"><div class="wrap wa-home">
 <div>
  <span class="label" data-scramble>[06] WhatsApp Business API</span>
  <h2 class="h2 split" style="margin-top:22px">WhatsApp that talks to your CRM.</h2>
  <p class="lede" data-rv style="margin-top:22px">Our own platform on Meta's official API: a team inbox, approved templates, campaigns and an AI agent that replies in Hinglish. For The Home Tuitions, every chat updates their CRM by itself.</p>
  <ul class="feat" data-stagger>
   <li>{IC["inbox"]}<div><b>One inbox for the team</b><span>Assign chats, add notes, and never lose a lead in someone's phone.</span></div></li>
   <li>{IC["spark"]}<div><b>AI agent, 24x7</b><span>Answers from your rate card in Hindi, English or Hinglish.</span></div></li>
   <li>{IC["plug"]}<div><b>Connected to your CRM</b><span>Enquiries, feedback and opt-outs land on the right record.</span></div></li>
  </ul>
  <div class="actions"><a class="btn" href="/whatsapp-api" data-magnetic>Explore WhatsApp API {ARROW}</a><span class="mono muted" style="align-self:center;font-size:.85rem">From ₹499 a month</span></div>
 </div>
 <div data-rv>{wa_phone()}</div>
</div></section>

<section class="sec" id="industries"><div class="wrap">
 {sec_head("[07] Who we work with", "Built for the businesses of Lucknow.", "Different businesses need different things from technology. These are the problems we solve most often.")}
 <div class="grid-4" data-stagger>{ind}</div>
</div></section>

<section class="sec" id="stack"><div class="wrap">
 {sec_head("[08] Technology", "Modern, proven tools. No lock-in.", "We choose technology for speed, security and how easy it will be to maintain in five years. Everything we use is widely known, so you're never stuck with one developer.")}
 <div class="stack" data-stagger>{stk}</div>
</div></section>

<section class="sec" style="padding-top:0"><div class="wrap">
 <div class="band" data-rv>
  <div>
   <span class="label" data-scramble>[09] Free website audit</span>
   <h2 class="h2 split" style="margin-top:22px;font-size:clamp(2rem,3.8vw,3.4rem)">Find out why your website isn't bringing enquiries.</h2>
   <ul class="check"><li>Speed on mobile and Core Web Vitals</li><li>Google indexing and SEO basics</li><li>Security, contact flow and two local competitors</li></ul>
   <div class="actions"><a class="btn" href="/audit" data-magnetic>Get my free audit {ARROW}</a></div>
  </div>
  {holo("seo")}
 </div>
</div></section>

<section class="sec sec--alt" id="faq"><div class="wrap">
 {sec_head("[10] Questions", "Before you ask.", center=True)}
 {faq_block(FAQS)}
</div></section>

{mega('Let\'s build something <span class="grad">remarkable.</span>', "Tell us what you want to build. The first conversation is free and there's no pressure to sign anything.")}
'''
    return page("public/index.html", "Web Works India — Website development, software and SEO in Lucknow",
                "Lucknow tech studio building business websites, e-commerce stores, custom software, CRM and ERP, SEO and WhatsApp automation. Free website audit.",
                "/", "", body, '<script type="module" src="/js/globe.js"></script>' + HOLO_JS, intro)

def services_index():
    rows = "".join(f'''<a class="svc-row spot hud" href="/services/{s["id"]}" data-holo-host data-cursor="Open" data-rv>
  {holo(s["id"])}
  <div class="body"><div style="display:flex;justify-content:space-between;gap:10px"><span class="idx">{num(i)} / {N:02d}</span><span class="time mono" style="font-size:.74rem;color:var(--ice)">From {START_PRICE.get(s["id"], "")}</span></div>
   <h2>{s["name"]}</h2><p>{s["who"]}</p>
   <span class="link">See what's included {ARROW}</span></div>
 </a>''' for i, s in enumerate(SERVICES))
    body = f'''
<section class="p-hero"><div class="bg-grid"></div><div class="wrap">
 <div class="crumbs"><a href="/">Home</a><i>/</i><span>Services</span></div>
 <span class="label" data-scramble>Services · {N:02d}</span>
 <h1 class="h1 split" style="margin-top:22px;max-width:14ch">Everything your business needs online.</h1>
 <p class="lede" data-rv>Eight services, each explained in detail: who it's for, what you get, how long it takes and how we charge. Not sure which one you need? <a class="link" href="/contact">Ask us</a> and we'll tell you honestly.</p>
</div></section>
<section class="sec" style="padding-top:20px"><div class="wrap"><div class="svc-grid">{rows}</div></div></section>
{mega('Not sure where to <span class="grad">start?</span>', "Start with a free audit of your current website, or message us what you have in mind.", ("Get a free audit", "/audit"))}
'''
    page("public/services/index.html", "Services — Web Works India, Lucknow",
         "Business websites, e-commerce, custom web apps, CRM and ERP, SEO, WhatsApp automation, UI/UX design and website maintenance in Lucknow.",
         "/services/", "services", body, HOLO_JS)

def service_page(i, s):
    grid = "".join(f'<div class="tile spot"><span class="idx">{num(k)}</span><h3>{a}</h3><p>{b}</p></div>' for k, (a, b) in enumerate(s["grid"]))
    inc = "".join(f"<li>{x}</li>" for x in s["includes"])
    chips = "".join(f"<span>{t}</span>" for t in s["tech"])
    others = [SERVICES[(i + k) % N] for k in range(1, 5)]
    wa_band = f'''<section class="sec"><div class="wrap"><div class="band" data-rv><div><span class="label">Our WhatsApp platform</span><h2 class="h2" style="margin-top:22px;font-size:clamp(2rem,3.6vw,3.2rem)">Web Works Connect: our own inbox, campaigns and AI for WhatsApp.</h2><div class="actions"><a class="btn" href="/whatsapp-api" data-magnetic>See WhatsApp API {ARROW}</a></div></div>{wa_phone()}</div></div></section>'''
    oth = "".join(f'<a class="other spot" href="/services/{o["id"]}" data-holo-host>{holo(o["id"])}<div><b>{o["name"]}</b><span>{o["short"]}</span></div></a>' for o in others)
    body = f'''
<section class="p-hero p-hero--split"><div class="bg-grid"></div><div class="wrap">
 <div>
  <div class="crumbs"><a href="/">Home</a><i>/</i><a href="/services/">Services</a><i>/</i><span>{num(i)}</span></div>
  <span class="label" data-scramble>Service {num(i)} / {N:02d}</span>
  <h1 class="h1 split" style="margin-top:22px">{s["name"]}</h1>
  <p class="lede" data-rv>{s["intro"]}</p>
  <div class="actions" data-rv style="margin-top:34px"><a class="btn btn--lg" href="#enquire" data-magnetic>Get a quote {ARROW}</a><a class="btn btn--wa btn--lg" href="{wa(f"Hello Web Works India, I'm interested in {s['name']}.")}" target="_blank" rel="noopener" data-magnetic>{WA_ICO}Discuss on WhatsApp</a></div>
 </div>
 <div data-holo-host>{holo(s["id"], "holo-big")}</div>
</div></section>

<section class="sec" style="padding-top:0"><div class="wrap">
 <div class="facts facts--4" data-stagger><div><span>Best for</span><b>{s["who"]}</b></div><div><span>Starting at</span><b class="price-b">{START_PRICE.get(s["id"], "On quote")}<small>+ GST · <a href="/pricing">see pricing</a></small></b></div><div><span>Typical timeline</span><b>{s["timeline"]}</b></div><div><span>How we charge</span><b>{s["engagement"]}</b></div></div>
</div></section>

<section class="sec sec--alt"><div class="wrap">
 {sec_head("[01] What we build", "Pick what fits your business.")}
 <div class="grid-4" data-stagger>{grid}</div>
</div></section>

<section class="sec"><div class="wrap">
 {sec_head("[02] What's included", "Everything in the box.", "No hidden extras. This is the standard scope, and the proposal lists exactly what you'll receive.")}
 <ol class="incl" data-stagger>{inc}</ol>
</div></section>

<section class="sec sec--alt"><div class="wrap">
 {sec_head("[03] Tools we use", "Proven technology, chosen for you.")}
 <div class="chips" data-stagger>{chips}</div>
</div></section>

{wa_band if s["id"] == "automation" else ""}
{related_work(s["id"])}

<section class="sec"><div class="wrap">
 {sec_head("[04] Questions", "Common questions.", center=True)}
 {faq_block(SERVICE_FAQ.get(s["id"], []) + [FAQS[2], FAQS[4]])}
</div></section>

<section class="sec sec--alt" id="enquire"><div class="wrap contact">
 <div>
  <span class="label" data-scramble>[05] Get a quote</span>
  <h2 class="h2 split" style="margin-top:22px">Tell us about your project.</h2>
  <p class="lede" data-rv style="margin-top:20px">Share a few details and we'll reply within one working day with questions or a written quote.</p>
  <div class="c-list" data-stagger>
   <a class="spot wa" href="{wa(f"Hello Web Works India, I'm interested in {s['name']}.")}" target="_blank" rel="noopener">{IC["wa"]}<span><small>WhatsApp</small><b>{pretty(WHATSAPP)}</b></span></a>
   <a class="spot" href="https://www.google.com/maps/search/?api=1&query={MAP_Q}" target="_blank" rel="noopener">{IC["pin"]}<span><small>Office</small><b>{ADDRESS[0]}, {ADDRESS[2]}</b></span></a>
  </div>
 </div>
 <div class="card spot" data-rv>{enquiry_form("project", s["name"])}</div>
</div></section>

<section class="sec"><div class="wrap">
 {sec_head("[06] Keep exploring", "Other services.")}
 <div class="others" data-stagger>{oth}</div>
</div></section>
'''
    page(f"public/services/{s['id']}.html", f"{s['name']} in Lucknow — Web Works India", f"{s['short']}. {s['who']}",
         f"/services/{s['id']}", "services", body, HOLO_JS)

# ====== REAL PROJECTS ======
# Screenshots live in public/img/work/<key>-{tall,phone}.webp (captured from the live sites).
PROJECTS = [
 dict(id="gotripa", key="gotripa", name="GoTripA", sub="Travel agency website and admin panel", url="https://gootripa.com", domain="gootripa.com",
  kind="Travel agency platform", accent="#F7931E", year="Live",
  summary="A travel website for a tour company selling pilgrimages and holiday packages across India and Nepal, with an admin panel that runs the packages, enquiries and quotes behind it.",
  brief="The company plans trips over WhatsApp and phone. It needed a website that shows every package with a clear starting price, gets travellers talking to a planner in one tap, and lets the office update trips and follow up enquiries without calling a developer.",
  built=[("Packages and destinations", "Every trip has its own page with the plan, photos and starting price, grouped by destination and kind of trip."),
         ("Trip planner form", "Travellers pick dates, people, hotel and budget, and the planner gets it all in one place."),
         ("Instant quote for planners", "The panel works out an estimate from saved rates, ready to send on WhatsApp."),
         ("WhatsApp and call first", "One tap to chat or call from every page, with a fixed bar at the bottom on phones."),
         ("Live Google reviews", "The rating and traveller reviews come straight from Google and refresh on their own."),
         ("Enquiry follow-ups", "Each enquiry moves from new to confirmed with notes and follow-up dates."),
         ("Alerts on the phone", "The team gets a phone notification and an email when an enquiry comes in."),
         ("Edit everything yourself", "Packages, prices, photos, page text and team logins are all changed from the admin panel.")],
  stack=["Node.js", "Express", "PostgreSQL", "Web push", "Google reviews"],
  services=["websites", "erp-crm", "seo"]),
 dict(id="thehometuitions-com", key="thtpro", name="The Home Tuitions", sub="THT Pro platform", url="https://www.thehometuitions.com", domain="thehometuitions.com",
  kind="Tutor marketplace", accent="#F97316", year="Live",
  summary="A two-sided marketplace that matches parents in Lucknow with verified home tutors, run by an admin team that checks every tutor and every requirement.",
  brief="Parents needed a dependable way to find a verified tutor near home, and tutors needed a steady flow of genuine tuition leads. Doing it over phone calls and spreadsheets didn't scale, so the business needed one platform for parents, tutors and the office team.",
  built=[("Smart tutor finder", "Parents filter by subject, class, board and locality, and book a free demo in one form."),
         ("Requirement posting", "Parents post what they need; the office reviews it before it goes live to tutors."),
         ("Tutor onboarding and KYC", "Tutors sign up, upload documents and get approved before they can apply."),
         ("Admin assignment", "Jobs are shared out across the office team so every lead has an owner."),
         ("Live tuition-job feed", "Approved requirements stream to tutors across the site."),
         ("Attendance and affiliates", "Class attendance tracking and a referral program for partners."),
         ("Installable web app", "Parents and tutors can add it to their home screen like an app."),
         ("Search pages", "Pages for every subject, class, board and Lucknow locality, built for Google."),
         ("WhatsApp wired to the CRM", "The WhatsApp Business API talks to the CRM directly: enquiries, job interest, demo feedback and opt-outs land on the right desk."),
         ("A bot that knows the CRM", "Parents ask for the status of their requirement on WhatsApp and get the live answer from the CRM."),
         ("Follow-ups that run themselves", "Template buttons, monthly re-asks and teacher check-ins are handled without anyone typing.")],
  stack=["Next.js 16", "React 19", "Tailwind CSS 4", "Django REST", "PostgreSQL", "Razorpay", "WhatsApp Business API"],
  services=["web-apps", "erp-crm", "automation", "seo"], eco=True),
 dict(id="radheyradheypanditji", key="rrp", name="Radhey Radhey Pandit Ji", sub="Pandit booking marketplace", url="https://www.radheyradheypanditji.in", domain="radheyradheypanditji.in",
  kind="Booking marketplace", accent="#B4472A", year="Live",
  summary="A Hindi-first booking platform for verified pandits in Lucknow, Kanpur, Prayagraj and Varanasi, with fixed dakshina packages and a dashboard for pandits.",
  brief="Families wanted to book a trusted pandit for a pooja at home without haggling over dakshina or chasing calls. Pandits wanted bookings they could accept from their phone. The office needed to see every booking in one place.",
  built=[("Pooja catalogue", "Griha Pravesh, Satyanarayan Katha, Mundan, weddings and more, each with fixed packages including samagri."),
         ("Hindi and English", "Hindi by default with a one-tap switch to English across the whole site."),
         ("Phone OTP login", "Customers and pandits sign in with their mobile number, no passwords."),
         ("Booking with auto-assignment", "Bookings are matched to an available pandit in the customer's city."),
         ("Online payments", "Razorpay checkout for advance and full payments."),
         ("Pandit dashboard", "Pandits manage availability, accept bookings and track payouts."),
         ("Office CRM panel", "Staff see every booking, customer and pandit in one internal panel."),
         ("City-aware browsing", "The chosen city is remembered across the visit.")],
  stack=["React", "Vite", "Django REST", "PostgreSQL", "JWT auth", "Razorpay"],
  services=["web-apps", "erp-crm", "websites"]),
 dict(id="thehometuitions-in", key="thti", name="The Home Tuitions", sub="Home tuition website", url="https://www.thehometuitions.in", domain="thehometuitions.in",
  kind="Lead-generation website", accent="#5B5BF7", year="Live",
  summary="A home tuition website for Lucknow built to turn searches into demo-class enquiries, with a live feed of tuition jobs for tutors.",
  brief="The business gets most of its customers from Google searches like 'home tutor in Gomti Nagar'. The site had to rank for those searches and make booking a free demo class take under a minute.",
  built=[("Free demo booking", "Name, mobile and locality in one short form, right in the first screen."),
         ("Live tuition jobs", "A running ticker and jobs page so tutors see new requirements as they come in."),
         ("Board and class pages", "CBSE, ICSE, UP Board, IB and IGCSE, Class 1 to 12, JEE and NEET."),
         ("Area pages", "Pages for localities across Lucknow, written for local search."),
         ("Blog and gallery", "Content that builds trust and brings in search traffic."),
         ("WhatsApp and call buttons", "One tap to reach the office from any page.")],
  stack=[],
  services=["websites", "seo"]),
 dict(id="connectmytutor", key="cmt", name="Connect My Tutor", sub="IIT-alumni tutor network", url="https://connectmytutor.in", domain="connectmytutor.in",
  kind="Education website", accent="#6B8E23", year="Live",
  summary="A website for a tutor network started by IIT Delhi alumni, offering home tuition and online tuition with separate paths for parents and tutors.",
  brief="The network needed a clear online presence that explains its two offerings, home tuition and online tuition, and lets parents and tutors each find their way in.",
  built=[("Two clear offerings", "Home tuition and online tuition, side by side on the first screen."),
         ("Parents and tutors", "Separate sections for families looking for a tutor and tutors who want to join."),
         ("Contact flow", "Phone and enquiry options on every page."),
         ("Mobile layout", "Works on phones, where most parents first visit.")],
  stack=[],
  services=["websites"]),
]
PROJ = {p["id"]: p for p in PROJECTS}

def device(p, size=""):
    """Laptop with the live site (scrolls on hover) and a phone overlapping it."""
    return f'''<div class="device {size}" style="--acc:{p["accent"]}" data-tilt aria-hidden="true">
  <div class="dv-glow"></div>
  <div class="laptop"><div class="lt-screen"><div class="lt-bar"><i></i><i></i><i></i><span>{p["domain"]}</span></div>
   <div class="lt-view"><img src="/img/work/{p["key"]}-tall.webp" alt="" loading="lazy" decoding="async" width="900" height="3250"></div></div>
   <div class="lt-base"></div></div>
  <div class="phone"><div class="ph-notch"></div><img src="/img/work/{p["key"]}-phone.webp" alt="" loading="lazy" decoding="async" width="520" height="1125"></div>
 </div>'''

EXT = '<svg class="arr" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8"/></svg>'

def project_card(p, i):
    tags = "".join(f"<span>{t}</span>" for t in (p["stack"][:4] or [p["kind"]]))
    return f'''<article class="proj spot" data-rv style="--acc:{p["accent"]}">
  <a class="proj-shot" href="/work/{p["id"]}" data-cursor="View">{device(p)}</a>
  <div class="proj-body">
   <div class="proj-top"><span class="idx">{num(i)} · {p["kind"]}</span><span class="live"><i></i>{p["year"]}</span></div>
   <h3><a href="/work/{p["id"]}">{p["name"]}</a></h3>
   <p>{p["summary"]}</p>
   <div class="tags">{tags}</div>
   <div class="proj-links"><a class="link" href="/work/{p["id"]}">Case study {ARROW}</a><a class="link link--ext" href="{p["url"]}" target="_blank" rel="noopener">{p["domain"]} {EXT}</a></div>
  </div>
 </article>'''

def work_grid():
    return '<div class="projs">' + "".join(project_card(p, i) for i, p in enumerate(PROJECTS)) + '</div>'

def work():
    n_market = sum(1 for p in PROJECTS if "marketplace" in p["kind"].lower())
    body = f'''
<section class="p-hero"><div class="bg-grid"></div><div class="wrap">
 <div class="crumbs"><a href="/">Home</a><i>/</i><span>Work</span></div>
 <span class="label" data-scramble>Selected work</span>
 <h1 class="h1 split" style="margin-top:22px;max-width:15ch">Platforms that run real businesses.</h1>
 <p class="lede" data-rv>Marketplaces, booking systems and lead-generation websites that are live today, used by parents, tutors, travellers, families and pandits every day. Open any of them, they're real.</p>
 <div class="stats stats--sm" data-stagger style="margin-top:44px">
  <div><b data-count="{len(PROJECTS)}">{len(PROJECTS)}</b><span>live client platforms</span></div>
  <div><b data-count="{n_market}">{n_market}</b><span>two-sided marketplaces</span></div>
  <div><b data-count="4">4</b><span>cities served by our booking platform</span></div>
  <div><b data-count="1">1</b><span>in-house CRM we run every day</span></div>
 </div>
 <div style="margin-top:46px" data-rv>{logo_strip("Brands we've built for")}</div>
</div></section>

<section class="sec" style="padding-top:20px"><div class="wrap">{work_grid()}</div></section>

<section class="sec sec--alt"><div class="wrap">
 <div class="case spot hud" data-rv>
  <div>
   <span class="badge" style="background:rgba(30,158,90,.1);color:#15803D">In-house · in production</span>
   <h2 class="h2" style="margin-top:20px;font-size:clamp(2rem,3.6vw,3.2rem)">Web Works CRM</h2>
   <p class="lede" style="margin-top:18px">Our own lead and project system. Every enquiry from this website lands in it within seconds, gets an owner and a follow-up date, and moves through a pipeline to payment.</p>
   <div class="tags"><span>Node.js</span><span>PostgreSQL</span><span>Role-based logins</span><span>Email alerts</span><span>Pipeline</span></div>
   <a class="btn" href="/services/erp-crm" data-magnetic>Build one for your business {ARROW}</a>
  </div>
  <div>{crm_mock()}</div>
 </div>
</div></section>

{mega('Your project <span class="grad">could be next.</span>', "Tell us what you want to build and we'll show you the work closest to it.")}
'''
    page("public/work/index.html", "Work — Web Works India", "Live platforms built by Web Works India: a travel agency platform, tutor marketplaces, a pandit booking platform and lead-generation websites.", "/work/", "work", body)

def case_page(i, p):
    built = "".join(f'<div class="tile spot"><span class="idx">{num(k)}</span><h3>{a}</h3><p>{b}</p></div>' for k, (a, b) in enumerate(p["built"]))
    svc = [s for s in SERVICES if s["id"] in p["services"]]
    svc_links = "".join(f'<a href="/services/{s["id"]}">{s["name"]}</a>' for s in svc)
    stack = "".join(f"<span>{t}</span>" for t in p["stack"])
    stack_sec = f'''<section class="sec"><div class="wrap">
 {sec_head("[03] Under the hood", "Built on proven technology.")}
 <div class="chips" data-stagger>{stack}</div>
</div></section>''' if p["stack"] else ""
    nxt = PROJECTS[(i + 1) % len(PROJECTS)]
    eco_sec = f'''<section class="sec sec--alt" id="whatsapp"><div class="bg-grid"></div><div class="wrap">
 {eco_block()}
 <div class="actions" data-rv style="margin-top:38px"><a class="btn" href="/whatsapp-api" data-magnetic>WhatsApp API for your business {ARROW}</a></div>
</div></section>''' if p.get("eco") else ""
    body = f'''
<section class="p-hero case-hero" style="--acc:{p["accent"]}"><div class="bg-grid"></div><div class="wrap">
 <div class="crumbs"><a href="/">Home</a><i>/</i><a href="/work/">Work</a><i>/</i><span>{num(i)}</span></div>
 <span class="label" data-scramble>Case study · {p["kind"]}</span>
 <h1 class="h1 split" style="margin-top:22px">{p["name"]}</h1>
 <p class="case-sub" data-rv>{p["sub"]}</p>
 <p class="lede" data-rv>{p["summary"]}</p>
 <div class="actions" data-rv style="margin-top:32px"><a class="btn btn--lg" href="{p["url"]}" target="_blank" rel="noopener" data-magnetic>Visit {p["domain"]} {EXT}</a><a class="btn btn--ghost btn--lg" href="/contact" data-magnetic>Build something similar</a></div>
 <div class="case-stage" data-rv>{device(p, "device--xl")}</div>
</div></section>

<section class="sec" style="padding-top:0"><div class="wrap">
 <div class="facts facts--4" data-stagger>
  <div><span>Type</span><b>{p["kind"]}</b></div>
  <div><span>Status</span><b><span class="live"><i></i>{p["year"]}</span></b></div>
  <div><span>Services</span><b class="svc-links">{svc_links}</b></div>
  <div><span>Website</span><b><a class="link" href="{p["url"]}" target="_blank" rel="noopener">{p["domain"]} {EXT}</a></b></div>
 </div>
</div></section>

<section class="sec sec--alt"><div class="wrap brief">
 <div><span class="label" data-scramble>[01] The brief</span><h2 class="h2 split" style="margin-top:22px">What needed solving.</h2></div>
 <p class="brief-text" data-rv>{p["brief"]}</p>
</div></section>

<section class="sec"><div class="wrap">
 {sec_head("[02] What we built", "Features, end to end.")}
 <div class="grid-4" data-stagger>{built}</div>
</div></section>

{eco_sec}
{stack_sec}

<section class="sec sec--alt"><div class="wrap">
 {sec_head("[04] The full page", "Scroll through the live site.", "A full-length capture of the homepage. Scroll inside the frame, or open the live site to click around.")}
 <div class="fullshot" data-rv>
  <div class="browser"><div class="browser-bar"><i></i><i></i><i></i><span>{p["domain"]}</span></div>
   <div class="fs-view" data-lenis-prevent><img src="/img/work/{p["key"]}-tall.webp" alt="Full homepage of {p["domain"]}" loading="lazy" decoding="async" width="900" height="3250"></div></div>
  <div class="fs-phone"><div class="phone phone--solo"><div class="ph-notch"></div><img src="/img/work/{p["key"]}-phone.webp" alt="{p["domain"]} on a phone" loading="lazy" decoding="async" width="520" height="1125"></div><p class="mono muted">Mobile view</p></div>
 </div>
</div></section>

<section class="sec"><div class="wrap">
 <a class="next-proj spot hud" href="/work/{nxt["id"]}" style="--acc:{nxt["accent"]}" data-cursor="Next">
  <span class="label">Next project</span>
  <h2 class="h2">{nxt["name"]}</h2>
  <p class="muted">{nxt["kind"]} · {nxt["domain"]}</p>
  <span class="link">View case study {ARROW}</span>
 </a>
</div></section>

{mega('Want something <span class="grad">like this?</span>', "Tell us about your business. We'll show you how a similar platform would work for you, and what it would cost.")}
'''
    page(f"public/work/{p['id']}.html", f"{p['name']} — {p['kind']} case study · Web Works India", f"{p['summary']}", f"/work/{p['id']}", "work", body)

def related_work(service_id):
    ps = [p for p in PROJECTS if service_id in p["services"]]
    if not ps: return ""
    cards = "".join(project_card(p, PROJECTS.index(p)) for p in ps[:2])
    return f'''<section class="sec sec--line"><div class="wrap">
 {sec_head("Related work", "Built by us, live today.")}
 <div class="projs">{cards}</div>
</div></section>'''

def about():
    mini = "".join(f'<a class="mini spot" href="/work/{p["id"]}" style="--acc:{p["accent"]}"><div class="mini-shot"><img src="/img/work/{p["key"]}-desk.webp" alt="{p["domain"]}" loading="lazy" decoding="async" width="1200" height="750"></div><div class="mini-body"><span class="idx">{p["kind"]}</span><b>{p["name"]}</b><span class="muted">{p["domain"]}</span></div></a>' for p in PROJECTS)
    vals = "".join(f'<div class="tile spot hud">{IC[ic].replace("<svg ", "<svg class=\"ico\" ", 1)}<h3>{a}</h3><p>{b}</p></div>' for ic, a, b in PROMISES)
    body = f'''
<section class="p-hero"><div class="bg-grid"></div><div class="wrap">
 <div class="crumbs"><a href="/">Home</a><i>/</i><span>About</span></div>
 <span class="label" data-scramble>About the studio</span>
 <h1 class="h1 split" style="margin-top:22px;max-width:16ch">A tech studio from Lucknow, building for the whole internet.</h1>
 <p class="lede" data-rv>Web Works India designs and builds websites, online stores, custom software and CRMs, and helps businesses get found on Google. One team does all of it, so your website, software and WhatsApp work together from day one.</p>
</div></section>

<section class="sec" style="padding-top:20px"><div class="wrap">
 <p class="manifesto split">We don't sell templates or vanity rankings. We build <em>systems that bring enquiries</em>, show you the work <em>every week</em>, and hand you <em>everything we build.</em></p>
</div></section>

<section class="sec sec--alt"><div class="wrap">
 {sec_head("[01] What you can count on", "Four promises, in writing.")}
 <div class="values" data-stagger>{vals}</div>
</div></section>

<section class="sec" id="process"><div class="bg-grid"></div><div class="wrap">
 {sec_head("[02] How we work", "From first call to launch day.", "Five stages, each with something you can see and approve.")}
 {steps_block()}
</div></section>

<section class="sec sec--alt"><div class="wrap">
 {sec_head("[03] Our work", "Platforms we've built.", "Each of these is live and used every day. Open the case study to see what went into it.")}
 <div class="mini-work" data-stagger>{mini}</div>
</div></section>

<section class="sec sec--alt"><div class="wrap">
 {sec_head("[04] Visit us", "Our office on Sitapur Road.")}
 <div class="office">
  <div class="tile spot hud">
   <span class="idx">Address</span>
   <p style="color:var(--text);font-size:1.15rem;line-height:1.5;margin:0">{"<br>".join(ADDRESS)}</p>
   <a class="btn btn--wa" href="{wa("Hello Web Works India, I'd like to visit your office.")}" target="_blank" rel="noopener">{WA_ICO}WhatsApp before you visit</a>
   <a class="link" href="https://www.google.com/maps/search/?api=1&query={MAP_Q}" target="_blank" rel="noopener">Directions in Google Maps {ARROW}</a>
  </div>
  <div class="map"><iframe title="Web Works India office on Google Maps" src="https://www.google.com/maps?q={MAP_Q}&output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
 </div>
</div></section>

{mega('Let\'s build <span class="grad">together.</span>', "The first conversation is free. Tell us where your business is today and where you want it to be.")}
'''
    page("public/about.html", "About — Web Works India, Lucknow", "Web Works India is a Lucknow tech studio: one team for websites, software, SEO and automation, with a written scope and weekly previews.", "/about", "about", body)

def pricing():
    def pkg(d):
        pop = d.get("popular")
        items = "".join(f"<li>{x}</li>" for x in d["items"])
        return f'''<div class="plan spot{" plan--pop hud" if pop else ""}">
  {'<span class="plan-badge">Most popular</span>' if pop else ''}
  <h3>{d["name"]}</h3><p class="plan-for">{d.get("for_", "")}</p>
  <div class="plan-price"><b>{d["price"]}</b><span>{d.get("note", "/ month")}</span></div>
  <p class="plan-meta">{("Ready in " + d["time"]) if d.get("time") else "Billed monthly · cancel anytime"}</p>
  <ul class="check">{items}</ul>
  <a class="btn{"" if pop else " btn--ghost"}" href="{wa(f"Hello Web Works India, I'm interested in the {d['name']} plan ({d['price']}).")}" target="_blank" rel="noopener" data-magnetic>Choose {d["name"]} {ARROW}</a>
 </div>'''
    others = "".join(f'<div class="price-row"><div><b>{a}</b><span>{c}</span></div><em>{b}</em></div>' for a, b, c in OTHER_PRICES)
    body = f'''
<section class="p-hero"><div class="bg-grid"></div><div class="wrap">
 <div class="crumbs"><a href="/">Home</a><i>/</i><span>Pricing</span></div>
 <span class="label" data-scramble>Pricing</span>
 <h1 class="h1 split" style="margin-top:22px;max-width:14ch">Clear prices. No surprises.</h1>
 <p class="lede" data-rv>Standard packages with everything listed, so you know what you're paying for before we talk. Every project still gets a written quote with the exact scope.</p>
</div></section>

<section class="sec" style="padding-top:10px"><div class="wrap">
 {sec_head("[01] Website packages", "Pick a starting point.", "One-time price. Domain and hosting are billed at actual cost in your name. GST extra.")}
 <div class="plans" data-stagger>{"".join(pkg(d) for d in WEB_PACKAGES)}</div>
</div></section>

<section class="sec sec--alt"><div class="wrap">
 {sec_head("[02] Everything else", "Starting prices for every service.", "The final price depends on scope. These are where projects usually begin.")}
 <div class="price-list" data-stagger>{others}</div>
</div></section>

<section class="sec"><div class="wrap">
 {sec_head("[03] After launch", "Care plans.", "Keep your site fast, safe and updated without hiring a developer. Monthly, cancel anytime.")}
 <div class="plans" data-stagger>{"".join(pkg(d) for d in CARE_PLANS)}</div>
</div></section>

<section class="sec sec--alt"><div class="wrap">
 {sec_head("[04] Questions", "About pricing.", center=True)}
 {faq_block(PRICING_FAQ)}
</div></section>

{mega('Get your exact <span class="grad">quote.</span>', "Tell us what you need. We'll reply within one working day with questions or a written quote.")}
'''
    page("public/pricing.html", "Pricing — Websites, software and SEO in Lucknow · Web Works India",
         "Website packages from ₹14,999, e-commerce from ₹49,999, SEO from ₹11,999/month and care plans from ₹1,499/month. Clear prices, written quotes.",
         "/pricing", "pricing", body)

WA_FAQ = [
 ("Is this the official WhatsApp Business API?", "Yes. Messages go through Meta's own WhatsApp Cloud API. There is no unofficial software or browser trick in between, and the number is registered to your own business on Meta."),
 ("Who do I pay for the messages?", "Meta charges for template messages by category at its published rates, billed to your own card in your Meta account. We don't add a markup on Meta's charges. Our plan is a separate monthly fee for the software."),
 ("I'm already on another WhatsApp provider. Can I move?", "Yes, and your number stays the same. The old provider removes its credit line from your WhatsApp account, you add your own card in Meta, and we connect the number. Meta lets you change the default payment method only between the 5th and the 25th of a month, so we plan the switch around that."),
 ("Can it connect to the CRM or software we already use?", "Yes. An API key lets your software send messages and add contacts, and a signed webhook forwards every incoming message to your URL. If you'd rather not build it yourself, we build the integration for you, like we did for The Home Tuitions."),
 ("Does the AI reply in Hindi?", "Yes. It answers in Hindi, English or Hinglish from the business details, questions and answers, website pages and rate cards you give it. Changes stay in a draft until you publish them, and when it can't answer, it hands the chat to your team."),
 ("Can a person take over from the bot?", "Yes. When someone on your team replies, they take the chat over and the bot stays quiet for 12 hours. One click hands it back to the bot."),
 ("What happens when someone says stop?", "“Stop” or “band karo” opts them out of offers at once, and campaigns skip them. Order updates and login codes still reach them. “Start” opts them back in."),
 ("Do I need a new number?", "No. You can use a number you already have. If it is with another WhatsApp API provider today, we move it over with you."),
]

SB = [("chart", "Overview"), ("inbox", "Inbox"), ("mega", "Campaigns"), ("tpl", "Templates"), ("team", "Contacts"), ("pipe", "Leads"), ("spark", "AI agent"), ("qr", "Links & QR"), ("tag", "Meta Ads"), ("rupee", "Billing & Usage")]

def app_win(active, inner, cls=""):
    side = "".join(f'<span class="ax-nav{" on" if t == active else ""}">{IC[i]}<em>{t}</em></span>' for i, t in SB)
    return f'''<div class="ax {cls}" aria-hidden="true"><div class="ax-bar"><i></i><i></i><i></i><span>Web Works Connect</span><em>Demo workspace · Lucknow</em></div>
  <div class="ax-body"><aside class="ax-side"><b class="ax-logo">W</b>{side}</aside><div class="ax-main">{inner}</div></div></div>'''

def av(t, c): return f'<span class="av" style="--c:{c}">{t}</span>'

def inbox_mock():
    chats = [("RS", "#7C3AED", "Riya Sharma", "Fees kitni hogi Class 9 ki?", "2m", '<span class="chip ai">AI</span>', True),
             ("AV", "#2563EB", "Amit Verma", "Demo kal 5 baje theek hai", "6m", '<span class="badge-n">2</span>', False),
             ("NK", "#DB2777", "Neha Kapoor", "📷 Photo", "12m", '<span class="chip wait">Waiting</span>', False),
             ("SG", "#059669", "Sanjay Gupta", "Payment ho gaya ✅", "25m", "", False),
             ("PS", "#D97706", "Pooja Singh", "STOP", "1h", '<span class="chip out">Opted out</span>', False),
             ("RK", "#0891B2", "Rahul Khanna", "Template · demo_reminder", "2h", "", False)]
    lst = "".join(f'<div class="ax-chat{" on" if on else ""}">{av(a, c)}<div><b>{n}</b><small>{m}</small></div><span class="ax-t">{t}{x}</span></div>' for a, c, n, m, t, x, on in chats)
    return f'''<div class="ib">
  <div class="ib-list">
   <div class="ib-h"><b>Inbox</b><span class="seg"><i class="on">Mine</i><i>All</i><i>Closed</i></span></div>
   <div class="ib-wait"><i></i>Waiting for a person · 1 · longest 4m</div>
   {lst}
  </div>
  <div class="ib-thread">
   <div class="ib-th">{av("RS", "#7C3AED")}<div><b>Riya Sharma</b><small>+91 98xxx xx210 · Gomti Nagar</small></div><span class="chip bot">Bot has this chat</span><span class="ax-btn">Take over</span></div>
   <div class="ib-msgs">
    <div class="m in">Hi, Class 9 CBSE maths ke liye home tutor chahiye, Gomti Nagar<i>5:01 pm</i></div>
    <div class="m out"><span class="m-ai">AI agent</span>Namaste Riya ji! Gomti Nagar me Class 9 CBSE maths ke tutors available hain. Classes kis time chahiye?<i>5:01 pm ✓✓</i></div>
    <div class="m in">Shaam 5 ke baad. Fees kitni hogi?<i>5:02 pm</i></div>
    <div class="m out"><span class="m-ai">AI agent</span>Fees area aur classes per week par depend karti hai. Rate card bhej rahi hoon 👇<span class="m-doc">{IC["tpl"]}<b>Rate-card-2026.pdf</b><small>PDF · 2 pages</small></span><i>5:02 pm ✓✓</i></div>
    <div class="m note"><b>Note · Neha</b>Call after 6 pm. Prefers a female tutor.</div>
   </div>
   <div class="ib-comp"><span>Type <kbd>/</kbd> for saved replies</span><em>Window open · 23h 58m</em></div>
  </div>
  <div class="ib-side">
   <div class="ib-p">{av("RS", "#7C3AED")}<b>Riya Sharma</b><small>Parent · since today</small></div>
   <div class="ib-tags"><span>Parent</span><span>Class 9</span><span class="hot">Hot lead</span></div>
   <dl><dt>Came from</dt><dd>QR · Gomti Nagar poster</dd><dt>Board</dt><dd>CBSE</dd><dt>Subject</dt><dd>Maths</dd><dt>Time</dt><dd>After 5 pm</dd></dl>
   <ul class="ib-tl"><li>Scanned the QR <i>5:01</i></li><li>AI saved the requirement <i>5:02</i></li><li class="ok">Sent to CRM <i>5:02</i></li></ul>
  </div>
 </div>'''

def campaign_mock():
    rows = [("Sent", 2400, 100), ("Delivered", 2316, 96.5), ("Read", 1702, 70.9), ("Replied", 431, 18.0)]
    bars = "".join(f'<div class="fn-r"><span>{k}</span><div class="fn-b"><i style="--w:{w}%"></i></div><b>{v:,}</b><em>{w:g}%</em></div>' for k, v, w in rows)
    return f'''<div class="cp">
  <div class="cp-h"><div><b>Weekend demo offer</b><small>Sat 10:00 am · tag: Parents, Gomti Nagar · marketing template</small></div><span class="chip done">Completed</span></div>
  <div class="cp-k"><div><small>Sent</small><b>2,400</b></div><div><small>Delivered</small><b>96.5%</b></div><div><small>Read</small><b>70.9%</b></div><div><small>Replied</small><b>431</b></div><div><small>Failed</small><b class="bad">84</b></div></div>
  <div class="fn">{bars}</div>
  <div class="cp-f"><b>Follow up in one click</b><span class="ax-btn">Read, no reply · 1,271</span><span class="ax-btn">Didn't read · 614</span><span class="ax-btn warn">Retry failed · 84</span></div>
  <div class="cp-cost">Meta cost for 2,316 delivered at ₹0.8631 each <b>≈ ₹1,999 + GST</b></div>
 </div>'''

def template_mock():
    return f'''<div class="tp">
  <div class="tp-form">
   <div class="tp-row"><label>Name</label><span class="inp mono">fee_reminder_hi</span></div>
   <div class="tp-row two"><div><label>Category</label><span class="inp">Utility</span></div><div><label>Language</label><span class="inp">Hindi</span></div></div>
   <div class="tp-row"><label>Header</label><span class="inp">📄 Document · fee-receipt.pdf</span></div>
   <div class="tp-row"><label>Body</label><span class="inp area">Namaste <u>{{{{1}}}}</u> ji, <u>{{{{2}}}}</u> ki fees ₹<u>{{{{3}}}}</u>, <u>{{{{4}}}}</u> tak due hai. Neeche button se pay kar sakte hain.</span></div>
   <div class="tp-row"><label>Buttons</label><span class="tp-btns"><span>🔗 Fees pay karein</span><span>↩ Call me</span></span></div>
   <div class="tp-st"><span class="dot-g"></span>Approved by Meta <small>Submitted 10:02 · approved 10:04</small></div>
  </div>
  <div class="tp-ph"><div class="tp-scr"><div class="tp-doc">📄 fee-receipt.pdf</div><p>Namaste <b>Riya</b> ji, <b>April</b> ki fees ₹<b>1,800</b>, <b>10 April</b> tak due hai. Neeche button se pay kar sakte hain.</p><small>5:30 pm</small><span>🔗 Fees pay karein</span><span>↩ Call me</span></div></div>
 </div>'''

def ai_mock():
    return f'''<div class="ag">
  <div class="ag-cfg">
   <div class="ag-h"><b>AI agent</b><span class="chip draft">Draft · 3 changes</span><span class="ax-btn pri">Publish</span></div>
   <small class="ax-lab">What it knows</small>
   <ul class="ag-k"><li>{IC["tpl"]}Business details<i>✓</i></li><li>{IC["bot"]}46 questions and answers<i>✓</i></li><li>{IC["web"]}12 website pages<i>✓</i></li><li>{IC["sheet"]}Rate card · PDF<i>✓</i></li></ul>
   <small class="ax-lab">Replies in</small>
   <div class="ag-l"><span>Hindi</span><span>English</span><span>Hinglish</span></div>
  </div>
  <div class="ag-side">
   <small class="ax-lab">Couldn't answer · 2</small>
   <ul class="ag-q"><li>“Sunday ko bhi class hogi?” <span>Add answer</span></li><li>“IGCSE ke tutor hain?” <span>Add answer</span></li></ul>
   <div class="ag-st"><div><small>Chats answered</small><b>184</b></div><div><small>Handed to team</small><b>9</b></div><div><small>Leads saved</small><b>37</b></div><div><small>AI cost this month</small><b>₹312</b></div></div>
  </div>
 </div>'''

def leads_mock():
    rows = [("Riya Sharma", "Class 9 · Maths", "₹2,000/mo", "hot", "QR poster"), ("Imran Ali", "Class 12 · Physics", "₹3,500/mo", "hot", "Meta ad"),
            ("Kavya Jain", "Class 5 · All subjects", "₹1,500/mo", "warm", "Website"), ("Deepak Yadav", "JEE · Chemistry", "Not told", "warm", "Campaign"),
            ("Ankita Rao", "Class 7 · English", "₹1,200/mo", "cold", "Messaged first")]
    tr = "".join(f'<div class="ld-r"><b>{n}</b><span>{r}</span><span>{bdg}</span><span class="tmp {t}">{t.title()}</span><span class="src">{s}</span></div>' for n, r, bdg, t, s in rows)
    return f'''<div class="ld">
  <div class="ld-h"><b>Leads</b><span class="seg"><i class="on">This week · 37</i><i>Hot · 12</i></span></div>
  <div class="ld-r ld-head"><span>Name</span><span>Requirement</span><span>Budget</span><span>Lead</span><span>Source</span></div>{tr}
  <div class="ld-ad">{IC["mega"]}<div><b>Click-to-WhatsApp ad · “Free demo class”</b><small>₹1,200 spent · 58 chats started · 14 leads</small></div></div>
 </div>'''

def report_mock():
    days = [38, 52, 44, 61, 70, 48, 82, 66, 74, 90, 58, 63, 79, 95]
    bars = "".join(f'<i style="--h:{d}%"></i>' for d in days)
    return f'''<div class="rp">
  <div class="rp-k"><div><small>Conversations</small><b>1,284</b><em class="up">+18% vs last month</em></div><div><small>First reply</small><b>2m 10s</b><em class="up">40s faster</em></div><div><small>Delivered</small><b>97.2%</b><em>of 6,410 sent</em></div><div><small>Spend this month</small><b>₹3,412</b><em>paid to Meta</em></div></div>
  <div class="rp-c"><div class="rp-h"><b>Messages per day</b><span><i class="lg m"></i>Marketing <i class="lg u"></i>Utility <i class="lg s"></i>Service</span></div><div class="rp-bars">{bars}</div></div>
 </div>'''

TOUR = [
 ("inbox", "Inbox", "One inbox for the whole team", ["Every chat with photos, PDFs and voice notes, in real time", "Assign, snooze, close, and leave notes only your team sees", "See who has the chat: the bot, a person, or nobody yet"], "Inbox", inbox_mock),
 ("camp", "Campaigns", "Campaigns you can actually measure", ["Send to a tag, everyone, a CSV or a Google Sheet", "Live sent, delivered, read and replied, then follow up in one click", "Quiet hours and daily limits, and campaigns pause on Meta's warnings"], "Campaigns", campaign_mock),
 ("tpl", "Templates", "Templates approved without the back-and-forth", ["Media headers, variables, and call, link, quick-reply or copy-code buttons", "15 ready templates in Hindi and English, written to pass review", "Approval or rejection shows up the moment Meta decides"], "Templates", template_mock),
 ("ai", "AI agent", "An AI agent that speaks like your staff", ["Learns from your details, rate cards, PDFs and website pages", "Replies in Hindi, English or Hinglish, day and night", "Every change is a draft first; publish when you're happy"], "AI agent", ai_mock),
 ("leads", "Leads & ads", "Leads that know where they came from", ["Requirement, budget and lead temperature saved from the chat", "Every contact shows its source: QR, link, ad, campaign or website", "Click-to-WhatsApp ad results next to the leads they brought"], "Leads", leads_mock),
 ("rep", "Reports", "Numbers straight from Meta", ["Paid and free messages per category and per day, from Meta's own counts", "Delivery funnel, first-reply time and team replies", "One CSV of every campaign with its estimated Meta cost"], "Overview", report_mock),
]

def tour_block():
    tabs = "".join(f'<button class="tr-tab{" on" if i == 0 else ""}" type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" aria-controls="tr-{k}" id="tt-{k}" data-tab="{k}"><span>{num(i)}</span>{t}</button>' for i, (k, t, *_r) in enumerate(TOUR))
    panes = "".join(f'''<div class="tr-pane{" on" if i == 0 else ""}" role="tabpanel" id="tr-{k}" aria-labelledby="tt-{k}">
   <div class="tr-copy"><h3>{h}</h3><ul class="check">{"".join(f"<li>{x}</li>" for x in pts)}</ul></div>
   <div class="tr-shot">{app_win(act, fn(), "ax--tour")}</div>
  </div>''' for i, (k, t, h, pts, act, fn) in enumerate(TOUR))
    return f'<div class="tr" data-tour><div class="tr-tabs" role="tablist" aria-label="Product tour">{tabs}</div>{panes}</div>'

def eco_svg():
    W, H = 1000, 470
    ys = [55 + i * 72 for i in range(6)]
    wa_x, wa_y, crm_x, crm_y = 405, 235, 595, 235
    p_in = "".join(f'<path id="ei{i}" d="M262 {y} C 330 {y}, 300 {wa_y}, {wa_x - 70} {wa_y}"/>' for i, y in enumerate(ys))
    p_out = "".join(f'<path id="eo{i}" d="M{crm_x + 70} {crm_y} C 700 {crm_y}, 670 {y}, 738 {y}"/>' for i, y in enumerate(ys))
    dots_in = "".join(f'<circle r="4" class="d-g"><animateMotion dur="{2.6 + (i % 3) * .4:.1f}s" begin="{i * .45:.2f}s" repeatCount="indefinite"><mpath href="#ei{i}"/></animateMotion></circle>' for i in range(6))
    dots_out = "".join(f'<circle r="4" class="d-o"><animateMotion dur="{2.6 + (i % 3) * .4:.1f}s" begin="{1.2 + i * .45:.2f}s" repeatCount="indefinite"><mpath href="#eo{i}"/></animateMotion></circle>' for i in range(6))
    box_in = "".join(f'<g class="eb"><rect x="22" y="{y - 21}" width="240" height="42" rx="12"/><text x="40" y="{y + 5}">{esc(t)}</text></g>' for t, y in zip(ECO_IN, ys))
    box_out = "".join(f'<g class="eb eb--o"><rect x="738" y="{y - 21}" width="240" height="42" rx="12"/><text x="756" y="{y + 5}">{esc(t)}</text></g>' for t, y in zip(ECO_OUT, ys))
    wa_path = IC["wa"].split(">", 1)[1].rsplit("</svg>", 1)[0]
    return f'''<svg class="eco-svg" viewBox="0 0 {W} {H}" role="img" aria-label="Messages flow from WhatsApp into the THT Pro CRM and out to the right people">
  <defs><linearGradient id="gwa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2BD17A"/><stop offset="1" stop-color="#0E8A47"/></linearGradient>
   <linearGradient id="gcrm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFA24D"/><stop offset="1" stop-color="#D4620E"/></linearGradient>
   <filter id="gl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="16"/></filter></defs>
  <g class="ew ew-in">{p_in}</g><g class="ew ew-out">{p_out}</g>
  <path id="emid" class="ew-mid" d="M{wa_x + 70} {wa_y - 14} L {crm_x - 70} {crm_y - 14}"/><path id="emid2" class="ew-mid" d="M{crm_x - 70} {crm_y + 14} L {wa_x + 70} {wa_y + 14}"/>
  <circle r="4" class="d-g"><animateMotion dur="1.4s" repeatCount="indefinite"><mpath href="#emid"/></animateMotion></circle>
  <circle r="4" class="d-o"><animateMotion dur="1.4s" begin=".7s" repeatCount="indefinite"><mpath href="#emid2"/></animateMotion></circle>
  {dots_in}{dots_out}{box_in}{box_out}
  <ellipse cx="{wa_x}" cy="{wa_y + 40}" rx="76" ry="34" fill="#1FA855" opacity=".45" filter="url(#gl)"/><ellipse cx="{crm_x}" cy="{crm_y + 40}" rx="76" ry="34" fill="#F38028" opacity=".45" filter="url(#gl)"/>
  <g class="en"><rect x="{wa_x - 70}" y="{wa_y - 62}" width="140" height="124" rx="26" fill="url(#gwa)"/><g transform="translate({wa_x - 16} {wa_y - 44}) scale(1.35)" fill="#fff">{wa_path}</g><text x="{wa_x}" y="{wa_y + 22}">WhatsApp</text><text x="{wa_x}" y="{wa_y + 42}" class="sm">Business API</text></g>
  <g class="en"><rect x="{crm_x - 70}" y="{crm_y - 62}" width="140" height="124" rx="26" fill="url(#gcrm)"/><g transform="translate({crm_x - 20} {crm_y - 46}) scale(1.25)" stroke="#fff" fill="none" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 27h24"/><rect x="6" y="15" width="5" height="12"/><rect x="13.5" y="9" width="5" height="18"/><rect x="21" y="5" width="5" height="22"/></g><text x="{crm_x}" y="{crm_y + 22}">THT Pro</text><text x="{crm_x}" y="{crm_y + 42}" class="sm">CRM</text></g>
 </svg>'''

BENTO_API = '''<pre class="code"><span class="c-m">POST</span> /v1/messages
<span class="c-k">Authorization:</span> Bearer wwc_••••••••
{
  <span class="c-k">"to"</span>: <span class="c-s">"919876543210"</span>,
  <span class="c-k">"template"</span>: <span class="c-s">"fee_reminder_hi"</span>,
  <span class="c-k">"language"</span>: <span class="c-s">"hi"</span>,
  <span class="c-k">"variables"</span>: [<span class="c-s">"Riya"</span>, <span class="c-s">"April"</span>, <span class="c-s">"1,800"</span>, <span class="c-s">"10 April"</span>]
}</pre>'''

def qr_svg():
    import random
    rnd = random.Random(7); cells = []
    for y in range(21):
        for x in range(21):
            if (x < 8 and y < 8) or (x > 12 and y < 8) or (x < 8 and y > 12): continue
            if rnd.random() < .48: cells.append(f'<rect x="{x}" y="{y}" width="1" height="1"/>')
    finder = lambda x, y: f'<rect x="{x + .5}" y="{y + .5}" width="6" height="6" fill="none" stroke="currentColor"/><rect x="{x + 2}" y="{y + 2}" width="3" height="3"/>'
    return f'<svg class="qr" viewBox="-1 -1 23 23" fill="currentColor" aria-hidden="true"><rect x="-1" y="-1" width="23" height="23" fill="#fff"/>{"".join(cells)}{finder(0, 0)}{finder(14, 0)}{finder(0, 14)}</svg>'

def bento_block():
    return f'''<div class="bn" data-stagger>
  <div class="bn-c bn-api spot"><span class="bn-k">{IC["plug"]}API and webhooks</span><h3>Plug it into anything you already use.</h3><p>Send messages and add contacts with an API key. Every incoming message is forwarded to your URL, signed.</p>{BENTO_API}</div>
  <div class="bn-c bn-qr spot"><span class="bn-k">{IC["qr"]}Links and QR</span><h3>Know which poster works.</h3>{qr_svg()}<div class="bn-stat"><span><b>182</b>scans</span><span><b>64</b>chats</span><span><b>19</b>leads</span></div><small class="muted">Gomti Nagar poster · sample</small></div>
  <div class="bn-c bn-sheet spot"><span class="bn-k">{IC["sheet"]}Google Sheets</span><h3>New rows become contacts.</h3><div class="sh"><div class="sh-r sh-h"><span>Name</span><span>Phone</span><span>Class</span></div><div class="sh-r"><span>Kavya</span><span>98xxx 12</span><span>5</span></div><div class="sh-r"><span>Imran</span><span>97xxx 40</span><span>12</span></div><div class="sh-r new"><span>Tanya</span><span>99xxx 07</span><span>8</span></div></div><small class="muted">Synced every hour, with a tag</small></div>
  <div class="bn-c bn-stop spot"><span class="bn-k">{IC["shield"]}Opt-outs</span><h3>“Band karo” is respected.</h3><div class="stop"><span class="m in">band karo</span><span class="chip out">Opted out of offers</span></div><p>Campaigns skip them. Order updates and login codes still go. “Start” brings them back.</p></div>
  <div class="bn-c bn-night spot"><span class="bn-k">{IC["clock"]}Sending rules</span><h3>Quiet hours, by themselves.</h3><div class="night"><span class="moon"></span><div><b>Campaign paused at 9:00 pm</b><small>Continues at 9:00 am · sample</small></div></div><p>Inbox replies, the bot and the AI are never held back.</p></div>
  <div class="bn-c bn-safe spot"><span class="bn-k">{IC["loop"]}Reliability</span><h3>Nothing gets lost. Not even at 2 am.</h3><ol class="safe"><li><b>Saved first</b><span>Every webhook is stored before Meta gets its OK</span></li><li><b>Retried</b><span>Anything left half-done is picked up again</span></li><li><b>Kept</b><span>Photos and PDFs stay after Meta deletes them at 30 days</span></li></ol></div>
  <div class="bn-c bn-tpl spot"><span class="bn-k">{IC["tpl"]}Ready-made templates</span><h3>Ready templates, written to pass review.</h3><div class="tpls"><span>order_confirmation</span><span>payment_reminder</span><span class="hi">appointment_reminder_hi</span><span>payment_received</span><span class="hi">lead_followup_hi</span><span>google_review</span><span class="hi">festive_offer_hi</span><span>otp_login</span><span>win_back</span></div><p>Orders, payments, bookings, leads, reviews, offers and login codes, in English and Hindi. One click opens them in the builder.</p></div>
  <div class="bn-c bn-team spot"><span class="bn-k">{IC["team"]}Team and numbers</span><h3>Many people. Many numbers. One login.</h3><div class="team">{av("MP", "#F38028")}{av("NK", "#DB2777")}{av("AS", "#2563EB")}{av("RT", "#059669")}<span class="more">+3</span></div><p>Admins and agents, and every WhatsApp number with its own settings.</p></div>
 </div>'''

INDUSTRY_MSGS = [
 ("Clinics", "appointment_reminder", "Namaste Sunita ji, Dr. Mehta ke saath aapka appointment kal 11:30 am par hai.", ["Confirm", "Reschedule"]),
 ("Coaching and schools", "fee_reminder_hi", "Aarav ki April ki fees ₹1,800, 10 April tak due hai.", ["Fees pay karein"]),
 ("Real estate", "site_visit", "Hi Rohit, your site visit to Green Valley is on Sunday at 4 pm. Our executive Amit will meet you at the gate.", ["Get directions", "Call Amit"]),
 ("Restaurants", "order_update", "Your order #1042 is out for delivery and will reach you in about 20 minutes.", ["Track order"]),
 ("Online stores", "cod_confirm", "You placed a cash-on-delivery order of ₹1,499. Please confirm so we can ship it today.", ["Confirm order", "Cancel"]),
 ("Travel", "trip_details", "Your Kedarnath trip starts on 12 May. Pickup at 5 am from Charbagh station. Have a great journey!", ["View itinerary"]),
]

def industries_block():
    def card(n, tpl, msg, btns):
        b = "".join(f'<span class="tb">{x}</span>' for x in btns)
        return f'<div class="in-c spot"><div class="in-top"><b>{n}</b><code>{tpl}</code></div><div class="in-chat"><div class="m tpl">{msg}<i>9:30 am</i>{b}</div></div></div>'
    return '<div class="in-g" data-stagger>' + "".join(card(*x) for x in INDUSTRY_MSGS) + '</div>'

WA_VS = [("Meta's message charges", "Billed by Meta to your own card, at Meta's rate", "Often resold inside the plan, with a margin"),
         ("AI agent", "Hindi, English and Hinglish, priced by replies", "Often an extra plan with a small reply limit"),
         ("Your CRM", "Webhook and API, or we build the integration", "Usually only on the top plans"),
         ("Support", "A Lucknow team on WhatsApp, in Hindi or English", "Tickets and email queues"),
         ("Your data", "Export contacts any time; media kept past 30 days", "Media gone when Meta deletes it")]

def calc_block():
    return '''<div class="calc" data-calc>
  <div class="calc-in">
   <div class="calc-f"><div class="calc-l"><label for="c-mk">Offer messages a month</label><small>Marketing · ₹0.8631 each</small></div><output data-o="mk">2,000</output><input id="c-mk" type="range" min="0" max="20000" step="250" value="2000" data-r="mk" data-rate="0.8631"></div>
   <div class="calc-f"><div class="calc-l"><label for="c-ut">Update messages a month</label><small>Utility · ₹0.115 each</small></div><output data-o="ut">3,000</output><input id="c-ut" type="range" min="0" max="20000" step="250" value="3000" data-r="ut" data-rate="0.115"></div>
   <div class="calc-f"><div class="calc-l"><label for="c-au">Login codes a month</label><small>Authentication · ₹0.115 each</small></div><output data-o="au">0</output><input id="c-au" type="range" min="0" max="10000" step="250" value="0" data-r="au" data-rate="0.115"></div>
   <p class="fine">Meta's rates for India before GST, as of December 2026. Meta can change them. Replies inside the 24-hour window follow Meta's own rules.</p>
  </div>
  <div class="calc-out">
   <span class="mono muted calc-cap">Your estimate</span>
   <div class="calc-big"><b data-t="total">₹2,444</b><span>a month to Meta</span></div>
   <div class="calc-row"><span>Meta charges</span><b data-t="meta">₹2,071</b></div>
   <div class="calc-row"><span>GST on Meta charges, 18%</span><b data-t="gst">₹373</b></div>
   <div class="calc-row"><span>Web Works Connect</span><b>from ₹499 + GST</b></div>
   <small class="calc-note">Paid straight to Meta from your card. None of it passes through us.</small>
  </div>
 </div>'''

def whatsapp_api():
    wa_demo = wa("Hello Web Works India, I'd like a demo of the WhatsApp Business API.")
    wa_rate = wa("Hello Web Works India, please send the WhatsApp API rate card.")
    wa_move = wa("Hello Web Works India, I want to move my WhatsApp number from another provider.")
    vs = "".join(f'<div class="why-row" data-rv><span class="why-k">{k}</span><span class="why-us"><i class="ok"></i>{u}</span><span class="why-them"><i class="no"></i>{t}</span></div>' for k, u, t in WA_VS)
    links = "".join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in ECO_LINKS)
    cal = "".join(f'<i class="{"on" if 5 <= d <= 25 else ""}">{d}</i>' for d in range(1, 32))
    body = f'''
<section class="wx-hero">
 <div class="wx-aura" aria-hidden="true"></div><div class="bg-grid"></div>
 <div class="wrap wx-hero-in">
  <a class="wx-pill" href="#tour"><i></i>Official Meta Cloud API · built in Lucknow <span>Take the tour →</span></a>
  <h1 class="wx-h1"><span class="ln"><span>WhatsApp, run like</span></span><span class="ln"><span><em class="wx-grad">real software.</em></span></span></h1>
  <p class="wx-lede">Web Works Connect gives your team one inbox, approved templates, measurable campaigns and an AI agent that replies in Hinglish. All on Meta's official API, all connected to your CRM.</p>
  <div class="actions wx-acts"><a class="btn btn--wa btn--lg" href="{wa_demo}" target="_blank" rel="noopener" data-magnetic>{WA_ICO}Book a free demo</a><a class="btn btn--ghost btn--lg" href="#calc" data-magnetic>What will it cost me?</a></div>
  <ul class="wx-trust"><li>No markup on Meta's charges</li><li>Your number, your Meta account</li><li>Plans from ₹499 a month</li></ul>
 </div>
 <div class="wrap wx-stage">
  <div class="wx-tilt">{app_win("Inbox", inbox_mock(), "ax--hero")}</div>
  <div class="fl fl-1"><span class="dot-g"></span><div><b>Template approved</b><small>fee_reminder_hi · Utility</small></div></div>
  <div class="fl fl-2"><div class="fl-ring" style="--p:71"><b>71%</b></div><div><b>Weekend demo offer</b><small>2,316 delivered · 71% read</small></div></div>
  <div class="fl fl-3">{IC["loop"]}<div><b>Sent to CRM</b><small>Enquiry · Class 9 Maths</small></div></div>
  <p class="wx-note">The real Web Works Connect layout · sample data</p>
 </div>
</section>

<section class="wx-facts"><div class="wrap"><div class="wx-fg" data-stagger>
 <div><b>₹0</b><span>markup on Meta's message charges</span></div>
 <div><b>3</b><span>languages the AI replies in: Hindi, English, Hinglish</span></div>
 <div><b>15</b><span>ready templates in Hindi and English</span></div>
 <div><b>1</b><span>login for inbox, campaigns, AI, ads and reports</span></div>
</div></div></section>

<section class="sec" id="tour"><div class="wrap">
 {sec_head("[01] Product tour", "Everything your team does on WhatsApp, in one place.", "Click through the screens. This is the layout of Web Works Connect, filled with sample data.")}
 {tour_block()}
</div></section>

<section class="sec sec--alt"><div class="wrap">
 {sec_head("[02] The small things", "The details that save hours every week.")}
 {bento_block()}
</div></section>

<section class="wx-dark" id="ecosystem"><div class="wrap">
 <div class="wx-dh">
  <div><span class="label" data-scramble>[03] Live example · The Home Tuitions</span><h2 class="h2 split" style="margin-top:22px">One WhatsApp number runs a whole tutor business.</h2></div>
  <p class="lede" data-rv>Parents, tutors and the office team all talk on one business number. We wired the WhatsApp Business API straight into the THT Pro CRM we built, so every chat lands on the right record, on the right desk, without anyone copying it.</p>
 </div>
 <div class="wx-ds" data-stagger>
  <div><b>High</b><span>quality rating from Meta</span></div>
  <div><b>1,00,000</b><span>messages a day: the number's limit on Meta</span></div>
  <div><b>12</b><span>live links between WhatsApp and the CRM</span></div>
  <div><b>3</b><span>audiences: parents, tutors and the office</span></div>
 </div>
 <div class="eco-wrap" data-rv>{eco_svg()}<div class="eco-m">{eco_block("", False)}</div></div>
 <ul class="wx-links" data-stagger>{links}</ul>
 <div class="actions" data-rv style="margin-top:40px"><a class="btn" href="/work/thehometuitions-com" data-magnetic>Read the THT case study {ARROW}</a><a class="btn btn--wa" href="{wa("Hello Web Works India, I want WhatsApp connected to my CRM like The Home Tuitions.")}" target="_blank" rel="noopener" data-magnetic>{WA_ICO}Build this for my business</a></div>
</div></section>

<section class="sec" id="industries"><div class="wrap">
 {sec_head("[04] For your business", "The messages your customers actually want.", "Approved templates that do a job: remind, confirm, update and collect. A few we set up most often.")}
 {industries_block()}
</div></section>

<section class="sec sec--alt" id="calc"><div class="wrap">
 {sec_head("[05] What it costs", "See your Meta bill before you start.", "Move the sliders to your monthly volume. Meta charges per message and you pay Meta directly, so this is what leaves your card.")}
 {calc_block()}
</div></section>

<section class="sec" id="plans"><div class="wrap">
 {sec_head("[06] Plans", "Start small. Connect everything later.", "Nothing is thrown away when you move up: the same number, contacts and templates carry on.")}
 <div class="plans wx-plans" data-stagger>
  <div class="plan spot"><h3>Connect</h3><p class="plan-for">The inbox, templates, campaigns, contacts and reports.</p><div class="plan-price"><b>₹499</b><span>/ month onwards</span></div><p class="plan-meta">+ GST · Meta charges billed by Meta</p><ul class="check"><li>Team inbox with notes and assignment</li><li>Templates with approval tracking</li><li>Campaigns with live reports</li><li>Contacts, tags, links and QR</li></ul><a class="btn btn--ghost" href="{wa_rate}" target="_blank" rel="noopener">Get the rate card</a></div>
  <div class="plan plan--pop spot"><span class="plan-badge">For CRMs</span><h3>Connect + your CRM</h3><p class="plan-for">Your software sends and receives WhatsApp messages directly.</p><div class="plan-price"><b>+₹1,000</b><span>/ month on Pro</span></div><p class="plan-meta">Webhook and API add-on</p><ul class="check"><li>API key to send messages and add contacts</li><li>Signed webhook for every incoming message</li><li>Delivery status back into your system</li><li>Help from our developers to wire it up</li></ul><a class="btn" href="{wa_demo}" target="_blank" rel="noopener">Talk to us</a></div>
  <div class="plan spot"><h3>Built for you</h3><p class="plan-for">A bot and CRM made around your process, like The Home Tuitions.</p><div class="plan-price"><b>{START_PRICE["automation"]}</b><span>setup</span></div><p class="plan-meta">+ ₹2,999 / month</p><ul class="check"><li>Flows for your leads, bookings or fees</li><li>Your CRM updated from every chat</li><li>Follow-ups and reminders that run themselves</li><li>We look after it every month</li></ul><a class="btn btn--ghost" href="/contact">Start a project</a></div>
 </div>
 <p class="fine" style="text-align:center;margin-top:22px">The AI agent is sold separately, priced by the number of replies. All prices plus GST.</p>
</div></section>

<section class="sec sec--alt" id="compare"><div class="wrap">
 {sec_head("[07] Why Connect", "What's different from a typical provider.", center=True)}
 <div class="why"><div class="why-row why-head"><span></span><span>Web Works Connect</span><span>A typical provider</span></div>{vs}</div>
</div></section>

<section class="sec" id="switch"><div class="wrap wx-sw">
 <div class="wx-sw-l">
  <span class="label" data-scramble>[08] Switching provider</span>
  <h2 class="h2 split" style="margin-top:22px">Already on another provider? Keep your number.</h2>
  <p class="lede" data-rv style="margin-top:22px">Moving to your own Meta billing is mostly paperwork, and we do it with you. The one thing to plan around is Meta's calendar.</p>
  <div class="cal" data-rv><div class="cal-h"><b>When Meta lets you change the card</b><small>5th to 25th of every month</small></div><div class="cal-g">{cal}</div></div>
  <a class="btn btn--wa" href="{wa_move}" target="_blank" rel="noopener" data-magnetic style="margin-top:28px">{WA_ICO}Help me switch</a>
 </div>
 <ol class="sw" data-stagger>
  <li><span>01</span><div><h3>Old credit line removed</h3><p>Your current provider removes its credit line from your WhatsApp account. We give you the exact message to send them.</p></div></li>
  <li><span>02</span><div><h3>Your card in Meta</h3><p>You add your own card as the default payment method, any day from the 5th to the 25th.</p></div></li>
  <li><span>03</span><div><h3>Number connected</h3><p>We connect the number, sync your approved templates from Meta and import your contacts.</p></div></li>
  <li><span>04</span><div><h3>Live, with your team</h3><p>A test message, a short training for your team, and you're running.</p></div></li>
 </ol>
</div></section>

<section class="sec sec--alt" id="faq"><div class="wrap">
 {sec_head("[09] Questions", "About the WhatsApp API.", center=True)}
 {faq_block(WA_FAQ)}
</div></section>

<section class="sec"><div class="wrap"><div class="wx-cta" data-rv>
 <div><span class="label">Free demo</span><h2 class="h2" style="margin-top:20px">See your own number in the inbox.</h2><p class="lede" style="margin-top:20px">We'll show you the inbox, a campaign report and the AI agent answering in Hinglish, with your business in it.</p>
  <div class="actions" style="margin-top:30px"><a class="btn btn--wa btn--lg" href="{wa_demo}" target="_blank" rel="noopener" data-magnetic>{WA_ICO}Book a free demo</a><a class="btn btn--ghost btn--lg" href="/contact" data-magnetic>Send an enquiry</a></div></div>
  {wa_phone(" wa-stage--cta")}
 </div></div></section>
'''
    faq_ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in WA_FAQ]}, ensure_ascii=False) + '</script>'
    page("public/whatsapp-api.html", "WhatsApp Business API connected to your CRM — Web Works India",
         "Official WhatsApp Business API with a team inbox, templates, campaigns, an AI agent in Hindi and Hinglish, and your CRM connected. No markup on Meta charges. Plans from ₹499 a month.",
         "/whatsapp-api", "wa", body, faq_ld + '<script src="/js/wa.js" defer></script>')

def audit():
    howit = [("Send your link", "Fill in the form with your website address and WhatsApp number."), ("A developer reviews it by hand", "Speed, SEO, security, contact flow and two local competitors. No automated score."), ("Get the report on WhatsApp", "A clear list of what to fix first, within 2 working days. No obligation.")]
    hw = "".join(f'<div class="tile spot hud"><span class="idx">{num(i)}</span><h3>{a}</h3><p>{b}</p></div>' for i, (a, b) in enumerate(howit))
    afaq = [("Is the audit really free?", "Yes. There's no charge and no obligation. If you want us to fix things afterwards, we'll send a separate quote."),
            ("Is this an automated score?", "No. A developer from our team opens your site, tests it on a phone and writes the report by hand."),
            ("I don't have a website yet. Can you still help?", "Yes. Message us on WhatsApp and we'll review your Google Business Profile and competitors instead.")]
    body = f'''
<section class="p-hero p-hero--split"><div class="bg-grid"></div><div class="wrap">
 <div>
  <div class="crumbs"><a href="/">Home</a><i>/</i><span>Free audit</span></div>
  <span class="label" data-scramble>Free website audit</span>
  <h1 class="h1 split" style="margin-top:22px">Find out why your website isn't bringing enquiries.</h1>
  <p class="lede" data-rv>Send us your website address. A developer from our team reviews it by hand and sends you a clear report with what to fix first. No automated score, no obligation.</p>
  <div class="actions" data-rv style="margin-top:34px"><a class="btn btn--lg" href="#audit-form" data-magnetic>Request my audit {ARROW}</a></div>
 </div>
 <div>{holo("seo", "holo-big")}</div>
</div></section>

<section class="sec" id="audit-form" style="padding-top:20px"><div class="wrap contact">
 <div>
  <span class="label" data-scramble>[01] What we check</span>
  <h2 class="h2 split" style="margin-top:22px">Five things that decide if visitors call you.</h2>
  <ul class="check" data-stagger style="margin-top:30px"><li>Speed on mobile and Core Web Vitals</li><li>Google indexing and SEO basics</li><li>Security: SSL, outdated plugins, exposed files</li><li>Contact flow: how easily a visitor can reach you</li><li>How you compare with two local competitors</li></ul>
 </div>
 <div class="card spot hud" data-rv>{enquiry_form("audit")}</div>
</div></section>

<section class="sec sec--alt"><div class="wrap">
 {sec_head("[02] How it works", "Three steps. Two working days.")}
 <div class="grid-3" data-stagger>{hw}</div>
</div></section>

<section class="sec"><div class="wrap">
 {sec_head("[03] Questions", "About the audit.", center=True)}
 {faq_block(afaq)}
</div></section>
'''
    page("public/audit.html", "Free website audit — Web Works India, Lucknow", "A developer reviews your website by hand: speed, SEO, security, contact flow and competitors. Report on WhatsApp within 2 working days.", "/audit", "audit", body, HOLO_JS)

def contact():
    mail = f'<a class="spot" href="mailto:{EMAIL}">{IC["mail"]}<span><small>Email</small><b>{EMAIL}</b></span></a>' if EMAIL else ""
    body = f'''
<section class="p-hero"><div class="bg-grid"></div><div class="wrap">
 <div class="crumbs"><a href="/">Home</a><i>/</i><span>Contact</span></div>
 <span class="label" data-scramble>Start a project</span>
 <h1 class="h1 split" style="margin-top:22px;max-width:14ch">Tell us what you want to build.</h1>
</div></section>

<section class="sec" style="padding-top:0"><div class="wrap contact">
 <div>
  <p class="lede" data-rv>Fill in the form, message us on WhatsApp, or walk into our office on Sitapur Road. The first conversation is free and there's no pressure to sign anything.</p>
  <div class="c-list" data-stagger>
   <a class="spot wa" href="{wa("Hello Web Works India, I'd like to discuss a project.")}" target="_blank" rel="noopener">{IC["wa"]}<span><small>WhatsApp</small><b>{pretty(WHATSAPP)}</b></span></a>
   <a class="spot" href="https://www.google.com/maps/search/?api=1&query={MAP_Q}" target="_blank" rel="noopener">{IC["pin"]}<span><small>Office</small><b>{ADDRESS[0]}, {ADDRESS[2]}</b></span></a>
   {mail}
   <div class="spot">{IC["clock"]}<span><small>Reply time</small><b>Within one working day</b></span></div>
  </div>
 </div>
 <div class="card spot hud" data-rv>{enquiry_form("project")}</div>
</div></section>

<section class="sec" style="padding-top:0"><div class="wrap"><div class="map" data-rv><iframe title="Web Works India office on Google Maps" src="https://www.google.com/maps?q={MAP_Q}&output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div></div></section>
'''
    page("public/contact.html", "Contact — Web Works India, Lucknow", "Start a project with Web Works India. WhatsApp us, visit our office on Sitapur Road, Lucknow, or send an enquiry.", "/contact", "contact", body)

def privacy():
    mail = f' or email <a href="mailto:{EMAIL}">{EMAIL}</a>' if EMAIL else ""
    sec = lambda h, t: f'<h2>{h}</h2>{t}'
    body = f'''
<section class="p-hero"><div class="bg-grid"></div><div class="wrap">
 <div class="crumbs"><a href="/">Home</a><i>/</i><span>Privacy policy</span></div>
 <span class="label">Last updated 30 November 2026</span>
 <h1 class="h1" style="margin-top:22px;max-width:16ch">Privacy policy</h1>
</div></section>
<style>.legal{{max-width:760px}}.legal h2{{font-size:1.35rem;margin:38px 0 12px}}.legal p,.legal li{{color:var(--muted,#a9b0bd);line-height:1.75}}.legal ul{{padding-left:20px;margin:0}}.legal li{{margin:6px 0}}.legal a{{text-decoration:underline}}</style>
<section class="sec" style="padding-top:0"><div class="wrap legal">
 <p>This policy explains what Web Works India ("we", "us"), a technology studio at {", ".join(ADDRESS)}, collects when you use www.webworksindia.in or message us on WhatsApp, and how we use it.</p>
 {sec("What we collect", '''<ul>
  <li><b>Enquiries:</b> your name, WhatsApp number, email (if you give it) and what you tell us about your project, when you fill a form on this site.</li>
  <li><b>Free website audit:</b> the website address you ask us to check.</li>
  <li><b>WhatsApp messages:</b> your number, your WhatsApp profile name and the messages you send to our WhatsApp Business number, including messages answered by our automated assistant.</li>
  <li><b>Basic technical data:</b> your IP address and browser type in our server logs, kept to keep the site secure and working.</li>
 </ul>''')}
 {sec("How we use it", '''<ul>
  <li>To reply to you, prepare quotes and deliver the work you ask for.</li>
  <li>To send you messages about your enquiry or project on WhatsApp or email.</li>
  <li>To send occasional updates and offers on WhatsApp, only if you have agreed to receive them. Reply STOP at any time to stop them.</li>
  <li>To keep our website and systems secure.</li>
 </ul><p>We do not sell your personal data.</p>''')}
 {sec("Who we share it with", '''<p>Only with the services that help us run our business, and only as much as they need:</p><ul>
  <li><b>Meta (WhatsApp Business Platform):</b> to send and receive WhatsApp messages.</li>
  <li><b>Render:</b> hosts this website and our systems.</li>
  <li><b>Neon:</b> stores our database.</li>
  <li><b>Brevo:</b> sends our emails.</li>
  <li><b>Anthropic:</b> powers our automated WhatsApp assistant, which reads the messages you send so it can reply.</li>
 </ul><p>We may also share data when the law requires it.</p>''')}
 {sec("How long we keep it", "<p>We keep enquiry and project details for as long as we work together and for up to 3 years after, unless the law requires longer. You can ask us to delete your data earlier.</p>")}
 {sec("Your choices", f"<p>You can ask us to see, correct or delete the personal data we hold about you, or stop messages from us. Message us on WhatsApp at {pretty(WHATSAPP)}{mail}, and we will act within 30 days.</p>")}
 {sec("Changes", "<p>If we change this policy, we will update this page and the date at the top.</p>")}
</div></section>'''
    page("public/privacy-policy.html", "Privacy policy — Web Works India", "How Web Works India collects, uses and protects your personal data on its website and WhatsApp.", "/privacy-policy", "", body)

def notfound():
    body = f'''<section class="p-hero" style="min-height:90vh;display:flex;align-items:center"><div class="bg-grid"></div><div class="wrap">
 <span class="label" data-scramble>Error 404 · signal lost</span>
 <h1 class="h1" style="margin:22px 0 0;font-size:clamp(5rem,20vw,16rem)"><span class="grad">404</span></h1>
 <p class="lede" style="margin:10px 0 30px">This page doesn't exist. The link may be old or mistyped.</p>
 <div class="actions"><a class="btn" href="/">Back to home {ARROW}</a><a class="btn btn--ghost" href="/services/">See services</a></div>
</div></section>'''
    page("public/404.html", "Page not found — Web Works India", "Page not found.", "/404", "", body)

def extras(urls):
    # the demo link that was shared earlier now points at the real homepage
    open("public/v2.html", "w", encoding="utf-8").write('<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><link rel="canonical" href="/"><meta http-equiv="refresh" content="0;url=/"><title>Web Works India</title><a href="/">Web Works India</a>')
    sm = "".join(f"<url><loc>{SITE}{u}</loc></url>" for u in urls)
    open("public/sitemap.xml", "w", encoding="utf-8").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    open("public/robots.txt", "w", encoding="utf-8").write(f"User-agent: *\nDisallow: /crm/\nDisallow: /api/\nSitemap: {SITE}/sitemap.xml\n")

urls = ["/"]
index()
services_index(); urls.append("/services/")
for i, s in enumerate(SERVICES):
    service_page(i, s); urls.append(f"/services/{s['id']}")
work(); about(); pricing(); audit(); contact(); privacy(); notfound(); whatsapp_api()
urls += ["/whatsapp-api", "/work/", "/about", "/pricing", "/audit", "/contact", "/privacy-policy"]
for i, p in enumerate(PROJECTS):
    case_page(i, p); urls.append(f"/work/{p['id']}")
extras(urls)
print("built", len(urls), "pages")
