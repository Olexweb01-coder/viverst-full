# Viverst Farm site generator.
# Writes every page of farm.viverst.com into ../public as plain static HTML.
# Edit content here, then run:  python apps/farm/tools/generate.py
# Needs Python 3.9+ and Pillow (pip install pillow). Then run the check:
#   node apps/farm/tools/check.mjs
import os, json, html, hashlib, shutil
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.normpath(os.path.join(HERE, '..', 'public'))
IMG = os.path.join(PUB, 'img')
SITE = 'https://farm.viverst.com'
WA = 'https://wa.me/2349060342734?text=' + 'Hello%20Viverst%20Farm%2C%20I%27d%20like%20to%20discuss%20a%20farm%20project.'
PHONE, PHONE_T, EMAIL = '+234 906 034 2734', '+2349060342734', 'farm@viverst.com'
dims = {}
for f in os.listdir(IMG):
    if f.endswith('-1280.webp'):
        w, h = Image.open(os.path.join(IMG, f)).size; dims[f[:-10]] = (w, h)

def img(n, alt, sizes='(max-width: 900px) 100vw, 50vw', eager=False, cls='', px=None, style=''):
    w, h = dims[n]
    a = f'<img src="img/{n}-1280.webp" srcset="img/{n}-640.webp 640w, img/{n}-1280.webp 1280w" sizes="{sizes}" width="{w}" height="{h}" alt="{html.escape(alt)}"'
    a += ' fetchpriority="high" decoding="async"' if eager else ' loading="lazy" decoding="async"'
    if cls: a += f' class="{cls}"'
    if px: a += f' data-px="{px}"'
    if style: a += f' style="{style}"'
    return a + '>'

def slides(items, h, side='', inner=False):
    ims = ''.join(img(n, a, '(max-width: 900px) 100vw, 50vw', cls='on' if i == 0 else '') for i, (n, a) in enumerate(items))
    if inner: return f'<div class="slides" data-slides style="position:absolute;inset:0">{ims}</div>'
    return f'<div class="clip rv {side} slides" data-slides style="height:{h}">{ims}</div>'
def reel(items):
    f = ''.join(f'<figure>{img(n, "", "340px")}<figcaption>{c}</figcaption></figure>' for n, c in items)
    return f'<div class="reel" aria-hidden="true"><div>{f}{f}</div></div>'

ARROW = '<svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
def ic(d, s=26, c='#18542a'): return f'<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{d}</svg>'
I = {
 'home': '<path d="M3 20h18M5 20V10l7-5 7 5v10"/><path d="M10 20v-5h4v5"/>',
 'sprout': '<path d="M12 22V11M12 11C12 7 9 5 5 5c0 4 3 6 7 6zM12 13c0-3 2.5-5 6-5 0 3.5-2.5 5-6 5z"/>',
 'crate': '<path d="M3 7h18v13H3zM8 7V4h8v3"/><path d="M3 12h18"/>',
 'chart': '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
 'inst': '<path d="M3 10l9-6 9 6M5 10v9M19 10v9M9 10v9M15 10v9M3 21h18"/>',
 'users': '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><circle cx="17" cy="9" r="2.5"/><path d="M15.5 14.2c3 .2 5.5 2.6 5.5 5.8"/>',
 'grad': '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/>',
 'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
 'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 005 5L15 13l5 2v4a2 2 0 01-2 2A16 16 0 013 6a2 2 0 012-2"/>',
 'chat': '<path d="M21 12a8 8 0 01-11.7 7.1L4 20l1-4.6A8 8 0 1121 12z"/>',
 'pin': '<path d="M12 21s-7-6.2-7-11a7 7 0 0114 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
 'info': '<circle cx="12" cy="12" r="9"/><path d="M12 8h.01M11 12h1v5h1"/>',
 'check': '<path d="M5 12l5 5L20 7"/>',
 'cal': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
 'field': '<path d="M3 20c4-6 14-6 18 0M5 16c3-4 11-4 14 0M8 12c2-2 6-2 8 0"/>',
 'leaf': '<path d="M5 19c0-9 6-14 15-14 0 9-5 15-14 15"/><path d="M5 19l7-7"/>',
 'cpu': '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
 'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
}
def btn(href, label, kind='', svc=None, arrow=True):
    k = f' class="btn {kind}"' if kind else ' class="btn"'
    s = f' data-service="{svc}"' if svc else ''
    return f'<a href="{href}"{k}{s}>{label}{" " + ARROW if arrow else ""}</a>'
def ticks(items): return '<ul class="ticks stg">' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'
TNAV = f'<div class="btns" style="margin-top:0">' + ''.join(f'<a class="btn ghost" href="#{h}" style="min-height:44px;padding:10px 18px">{t}</a>' for h,t in [('training','Training home'),('training-courses','Courses'),('training-calendar','Calendar'),('training-organisations','For organisations'),('training-resources','Resources')]) + '</div>'
def eyebrow(t): return f'<p class="eyebrow">{t}</p>'
def head(eb, h, lede='', right=''):
    return f'<div class="head"><div class="rv">{eyebrow(eb)}<h2>{h}</h2>{f"<p class=lede>{lede}</p>" if lede else ""}</div>{f"<div class=rv>{right}</div>" if right else ""}</div>'

def phero(crumbs, title, lede, image, alt, btns_html):
    cr = ' <span aria-hidden="true">/</span> '.join(f'<a href="{h}">{t}</a>' if h else f'<span>{t}</span>' for t, h in crumbs)
    return f'''<header class="phero"><div class="w g"><div class="in">
<nav class="crumbs ld" aria-label="Breadcrumb">{cr}</nav>
<h1><span class="ldm"><span>{title}</span></span></h1>
<p class="lede ld" style="--i:2">{lede}</p>
<div class="btns ld" style="--i:3">{btns_html}</div></div>
<div class="phx" aria-hidden="true">
<div class="hx-layer" data-depth="10"><span class="hx-blob" style="right:-14%;top:-6%;width:66%;aspect-ratio:1;background:radial-gradient(circle,rgba(154,188,5,.4),rgba(154,188,5,0) 68%)"></span></div>
<div class="hx-layer" data-depth="24"><svg class="hx-ring spin" viewBox="0 0 560 620"><polygon points="280,4 548,159 548,461 280,616 12,461 12,159" fill="none" stroke="#9abc05" stroke-width="2"/></svg><svg class="hx-ring spin rev" viewBox="0 0 560 620" style="inset:6%;width:88%;height:88%"><polygon points="280,4 548,159 548,461 280,616 12,461 12,159" fill="none" stroke="#18542a" stroke-opacity=".25" stroke-width="2" stroke-dasharray="6 10"/></svg></div>
<div class="hx-layer" data-depth="14"><div class="hx-win">{img(image, alt, '(max-width:700px) 320px, 460px', eager=True)}</div></div></div></div></header>'''

def ctaband(h, p, image, b1, b2='', alt_line=True):
    return f'''<section class="ctab on-dark">{img(image, '', '100vw', px=6)}<div class="w rv">
<h2>{h}</h2><p>{p}</p><div class="btns">{b1}{b2}</div>
{f'<p class="alt">Or email <a href="mailto:{EMAIL}">{EMAIL}</a> · call {PHONE}</p>' if alt_line else ''}</div></section>'''

SERVICES = {
 'farm-setup': dict(name='Farm Setup &amp; Development', short='Farm Setup', n='01', image='aerial-view-of-farm-plots', alt='Aerial view of farm plots laid out in blocks',
   hero='tractor-ploughing-field-at-sunset', hero_alt='Tractor ploughing a field at sunset',
   one='Plan and coordinate the development of a farm, from site assessment and layout to infrastructure and operational readiness.',
   problem='You have land, a farm idea or an underdeveloped site, and you need a clear route to a planned, working farm with the right production model, infrastructure and operating arrangements.',
   who=['Landowners who want to know what their land can support','First-time farmers who are not sure where to begin','Investors and business owners establishing a farm as a business','Institutions starting a new agricultural project'],
   inc=[('Feasibility and pre-development assessment','Initial consultation and a review of your goals, proposed enterprise, land details, access, water availability, market considerations, likely constraints and implementation requirements.'),
        ('Land and site assessment','Site inspection, land-use and access review, topography and drainage observations, water-source review, and soil sampling coordinated with an appropriate laboratory.'),
        ('Farm business and production planning','Enterprise selection, production objectives, scale and phasing, input and labour assumptions, a production calendar, a preliminary operating budget and risk considerations.'),
        ('Farm layout and master planning','Zoning of production areas, access routes, water points, storage, staff facilities, waste management and space for future expansion.'),
        ('Land development and preparation','Coordination of clearing, stumping where required, ploughing, harrowing, ridging, beds, drainage and other site preparation.'),
        ('Infrastructure and water systems','Planning or coordination of fencing, access roads, borehole or water storage, irrigation, drainage, power, basic storage and farm structures.'),
        ('Equipment and input sourcing','Specification and sourcing support for planting materials, tools, machinery, irrigation equipment, fertilisers and crop protection inputs, within your budget and through approved suppliers.'),
        ('Farm mobilisation and commissioning','A work plan, supplier coordination, staffing support, operating procedures, an initial production schedule and a readiness review before operations begin.')],
   need=['Farm location: state, LGA and nearest town','Approximate land size and whether the land is already secured','The enterprise you have in mind, or “not decided yet”','What you know about water on or near the site','Any existing surveys, soil tests, site photos or plans','Your timeline and, if known, a budget range'],
   outputs=['Assessment notes and site requirements','Feasibility summary and recommended enterprise','Farm layout or master plan','Preliminary production plan and operating budget','Mobilisation plan and readiness review'],
   bounds=['Infrastructure works, machinery, inputs, laboratory analysis and specialist works are quoted separately and may be delivered through vetted partners.','Land acquisition, titling and legal documentation are not included.','Plans depend on site conditions, water availability, budget and the scope you agree with us.'],
   cta='Request a Farm Assessment'),
 'production': dict(name='Agricultural Production', short='Production', n='02', image='seedlings-on-drip-irrigation', alt='Young seedlings growing along drip irrigation lines',
   hero='farmer-tending-tomato-rows', hero_alt='Farmer tending staked tomato rows',
   one='Support production activities through planning, field operations, crop care, monitoring and harvest coordination.',
   problem='Production succeeds or fails on timing and execution. We plan, carry out and supervise the field activities that take a crop from preparation through planting, care and harvest.',
   who=['Farm owners who need production carried out and supervised','Agribusinesses and buyers with a defined production requirement','Investors running a production season for the first time','Institutions delivering managed production projects'],
   inc=[('Production planning','Crop or enterprise planning, a seasonal calendar, production targets, field allocation, an input and labour schedule, an activity budget and a risk plan.'),
        ('Land preparation and planting coordination','Field preparation, seed or planting material planning, spacing and planting recommendations, planting supervision and establishment checks.'),
        ('Crop nutrition and soil fertility','Soil test interpretation where available, nutrient planning, fertiliser or organic amendment scheduling, application records and field monitoring.'),
        ('Water and irrigation management','Water-use planning, irrigation scheduling, moisture monitoring and coordination of drip, sprinkler or other suitable systems where available.'),
        ('Weed, pest and disease management','Field scouting, identification and escalation, integrated pest management planning and responsible use of approved products by trained personnel.'),
        ('Field operations and supervision','Activity scheduling, field staff supervision, work records, input use monitoring, progress updates and corrective action tracking.'),
        ('Mechanisation coordination','Suitable machinery and operators for land preparation, planting, spraying or harvesting, when available through Viverst or vetted partners.'),
        ('Harvest and primary post-harvest handling','Harvest scheduling, field collection, sorting and grading coordination, and basic handling, drying or temporary storage planning to reduce avoidable losses.'),
        ('Contract or managed production','Production against a defined crop, quantity, location, quality specification and timeline, subject to capacity, feasibility and a written agreement.')],
   need=['Crop or enterprise, or “not decided yet”','Field location and production area','Season or intended start date','Current stage: not started, land prepared, planted or in season','Inputs, equipment and labour already available','Any existing field records, and buyer specifications if production is for a buyer'],
   outputs=['Production plan and seasonal calendar','Activity schedule with input and labour plan','Field records and scouting notes','Progress updates with photos','Harvest records'],
   bounds=['Inputs, mechanisation and casual labour are quoted separately unless included in your agreement.','Crop protection products are applied only by trained personnel, following label directions.','No yield is guaranteed: results depend on weather, inputs, site conditions and management.','Contract production is subject to capacity, feasibility and a written agreement.'],
   cta='Submit a Production Enquiry'),
 'farm-management': dict(name='Farm Management', short='Farm Management', n='03', image='farmer-beside-maize-field', alt='Farmer standing beside a maize field',
   hero='farm-records-on-laptop', hero_alt='Farm manager updating records on a laptop in the field',
   one='Oversee agreed farm operations, people, inputs, records and performance through structured management and reporting.',
   problem='Many farms lose value through weak supervision, missing records and unclear responsibilities. We provide full or partial oversight so daily activities, people, resources and performance are managed against an agreed plan.',
   who=['Owners of existing farms who cannot be on site every day','Business owners and investors who need accountable oversight','Farms that need better records, supervision or cost control','Institutions running farms or managed production projects'],
   inc=[('Full farm operations management','Day-to-day planning and oversight of agreed farm activities, with defined authority, reporting lines and performance indicators.'),
        ('Farm operations and SOPs','An operating calendar, standard operating procedures, task lists, field logs, record templates, and escalation and approval processes.'),
        ('Staff and workforce coordination','Role definitions, workforce schedules, attendance and task monitoring, supervision, induction and basic safety briefings.'),
        ('Procurement and inventory control','Input requests, supplier coordination, purchase records, a stock register, usage monitoring, storage and reconciliation.'),
        ('Budgeting and cost monitoring','An operating budget, planned versus actual expense tracking, cost per hectare or unit where suitable, approvals and variance reporting.'),
        ('Production monitoring and reporting','Field inspections, crop or enterprise progress, activity completion, observed risks, an issue log, photo updates and agreed periodic reports.'),
        ('Harvest and sales coordination','Harvest readiness, labour and logistics coordination, quantity and quality records, and buyer coordination where included in the agreement.'),
        ('Farm performance review','A review of agreed indicators such as planted area, activity completion, input use, establishment, yield and cost data where reliable records exist.')],
   need=['Farm location, size and enterprise','Whether the farm is currently active','Current staff and management arrangement','Existing records, budgets or reports, if any','The level of support you want: full or partial','Decision-making authority and spending limits you are comfortable delegating'],
   outputs=['Operating calendar and SOPs','Staff schedules and task records','Stock register and procurement records','Budget versus actual reports','Periodic reports with photos and a performance review'],
   bounds=['Authority, spending limits and reporting lines are agreed in writing before work starts.','Buyer and market coordination is included only where your agreement says so.','Performance is reported against agreed indicators where reliable records exist; outcomes still depend on weather, inputs and market conditions.'],
   cta='Discuss Farm Management'),
 'advisory': dict(name='Advisory &amp; Training', short='Advisory &amp; Training', n='04', image='soil-check-by-hand', alt='Hand checking a sample of farm soil',
   hero='group-working-in-field', hero_alt='Group working together in a rice field',
   one='Farm assessments, technical guidance, farm health checks and practical training for farmers, farm teams and institutions.',
   problem='Sometimes you do not need a full service, just a clear, practical view of what is working, what is not and what to do next, or a team that is better equipped to run the farm.',
   who=['Farmers who want a second opinion or a farm review','Farm teams and supervisors who need practical skills','Cooperatives and farmer groups','Institutions, companies and development organisations'],
   inc=[('Farm health check and operational audit','A review of the farm’s current setup, records, practices, constraints and priority improvement areas.'),
        ('Agronomic advisory','Crop selection, production practices, nutrient management, pest and disease prevention and seasonal planning.'),
        ('Climate-smart farm planning','Practical guidance on changing rainfall patterns, planting windows, water management, soil cover, resilient practices and weather-informed decisions.'),
        ('Agribusiness planning','Farm concept development, an operational model, a production calendar, preliminary cost assumptions and an implementation roadmap.'),
        ('Farmer and farm-worker training','Practical sessions on production practices, safe input handling, record keeping, soil and water management and farm operations.'),
        ('Extension and field support','Scheduled farm visits, demonstrations, follow-up support and issue escalation, at an agreed frequency and coverage.')],
   need=['The topic or problem you want help with','Your farm or organisation context','Number of participants, for training','Preferred format: on site, field practical, online or blended','Location and preferred dates'],
   outputs=['Farm health-check report with priority actions','Advisory notes and recommendations','Training materials and attendance records','Visit and follow-up reports'],
   bounds=['Guidance is based on the information available and conditions observed at the time.','Laboratory and specialist services are arranged through third parties and quoted separately.','Training topics are confirmed against approved facilitators and delivery capacity.'],
   cta='Request Advisory or Training'),
}

def service_card(k, v):
    s = SERVICES[k]
    return f'''<a class="card" href="#{k}">
<span class="ph">{img(s["image"], s["alt"], "(max-width:900px) 100vw, 33vw")}</span>
<span class="bd"><b style="font-family:var(--serif);color:var(--lime-t)">{s["n"]}</b><h3 style="margin-top:6px">{s["name"]}</h3><p>{s["one"]}</p>
<ul>{''.join(f"<li>{t}</li>" for t,_ in s["inc"][:4])}</ul><span class="link">Explore {s["short"].lower() if k!="advisory" else "advisory"}</span></span></a>'''

HELPER = [('I have land but need to know what can be developed.','Farm Assessment','farm-setup'),
 ('I want to start a farm but don’t know where to begin.','Farm Setup','farm-setup'),
 ('I need help carrying out production activities.','Production','production'),
 ('I already have a farm but need someone to oversee operations.','Farm Management','farm-management'),
 ('I need technical guidance, training or a farm review.','Advisory &amp; Training','advisory')]
def helper():
    return '<div class="rows stg">' + ''.join(f'<a class="row" href="#{h}"><span>{t}</span><b>{r}</b><span class="arr" aria-hidden="true" style="flex:none">→</span></a>' for t, r, h in HELPER) + '</div>'

AUD = [('home','Landowners and new farmers','Have land assessed, a farm planned and the setup coordinated.'),
 ('sprout','Existing farm owners','Better structure, records, supervision and day-to-day management.'),
 ('crate','Agribusinesses and buyers','Production coordinated against a defined requirement.'),
 ('chart','Investors and business owners','Understand what it takes to establish and run a farm as a business.'),
 ('inst','Institutions and programmes','Implementation, farmer training and managed production projects.')]

FLOW5 = [('Discover and assess','Your goals, land or farm status, location, size and constraints.'),('Plan and scope','Activities, resources, responsibilities, timeline and terms, in a proposal.'),('Set up or mobilise','Agreements confirmed, resources scheduled and the site prepared.'),('Operate and monitor','Agreed work carried out, supervised and recorded.'),('Review and improve','Results, issues and next steps in a periodic report.')]
def flow(items, dark=True):
    return f'<ol class="flow stg" style="--n:{len(items)}">' + ''.join(f'<li><span class="n">{i+1}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(items)) + '</ol>'

WHY = [('Practical planning','Plans built around your land, enterprise, budget and real farm conditions.'),('Structured execution','Work plans, schedules and supervision so activities happen when they should.'),('Accountable management','Defined authority, reporting lines and agreed indicators.'),('Clear reporting','Field records, photo updates and periodic reports you can act on.'),('Value-chain awareness','Where agreed, a link to Viverst Agro’s processing, packaging and distribution.')]
def why():
    return '<div class="why stg">' + ''.join(f'<div><b class="k">{i+1:02d}</b><span><strong style="font-size:17.5px">{t}</strong><p>{d}</p></span></div>' for i, (t, d) in enumerate(WHY)) + '</div>'

MOS = [('tractor-preparing-land','Tractor preparing land for planting','Land preparation and mechanisation'),('greenhouse-seedling-tables','Seedling tables inside a greenhouse','Protected crop production'),('harvested-rice-grain','Farmer pouring harvested rice grain from his hands','Harvest and post-harvest handling'),('poultry-house-laying-hens','Brown laying hens in a poultry house','Poultry'),('young-cattle-at-feeding-rail','Young cattle at a feeding rail','Cattle')]
def mosaic():
    return '<div class="mos">' + ''.join(f'<figure class="clip rv" style="--i:{i}">{img(n, a, "(max-width:900px) 100vw, 50vw" if i==0 else "(max-width:900px) 50vw, 25vw", px=5)}<figcaption>{c}</figcaption></figure>' for i, (n, a, c) in enumerate(MOS)) + '</div>'

def hero_home():
    frames = [('agronomist-inspecting-crops','Agronomist inspecting young crops'),('farmland-at-sunset','Farmland at sunset'),('cassava-farmer-in-field','Cassava farm in Akwa Ibom'),('greenhouse-seedling-tables','Seedling house'),('vegetables-in-crates','Fresh produce in crates')]
    f_html = ''.join(f'<div class="hx-f" style="animation-delay:{i*5}s">{img(n, "", "(max-width:900px) 90vw, 540px", eager=(i==0))}</div>' for i, (n, c) in enumerate(frames))
    caps = ''.join(f'<span style="animation-delay:{i*5}s">{c}</span>' for i, (n, c) in enumerate(frames))
    sp = ic(I['sprout'], 34)
    return f'''<section class="hero"><div class="w hero-in"><div class="in">
<p class="chip ld"><i aria-hidden="true"></i>Build · Produce · Manage</p>
<h1 style="margin-top:22px"><span class="ldm"><span style="--i:1">From farm setup</span></span><span class="ldm alt"><span style="--i:2">to productive operations.</span></span></h1>
<p class="lede ld" style="--i:4">We provide practical agricultural services that help turn farm ideas, land and existing operations into organised, well-managed production systems.</p>
<div class="btns ld" style="--i:5">{btn("#request-assessment","Request a Farm Assessment")}{btn("#services","Explore Our Services","ghost",arrow=False)}</div>
<p class="cue ld" style="--i:6"><i aria-hidden="true"></i>Farm Setup · Agricultural Production · Farm Management</p></div>
<div class="hx" aria-hidden="true">
<div class="hx-layer" data-depth="10"><span class="hx-blob" style="right:-12%;top:-4%;width:68%;aspect-ratio:1;background:radial-gradient(circle,rgba(154,188,5,.45),rgba(154,188,5,0) 68%)"></span><span class="hx-blob" style="left:-8%;bottom:0;width:58%;aspect-ratio:1;background:radial-gradient(circle,rgba(255,201,38,.38),rgba(255,201,38,0) 68%);animation-delay:-7s"></span></div>
<div class="hx-layer" data-depth="26"><svg class="hx-ring spin" viewBox="0 0 560 620"><polygon points="280,2 552,159 552,461 280,618 8,461 8,159" fill="none" stroke="#9abc05" stroke-width="2"/></svg><svg class="hx-ring spin rev" viewBox="0 0 560 620" style="inset:-8%;width:116%;height:116%"><polygon points="280,2 552,159 552,461 280,618 8,461 8,159" fill="none" stroke="#18542a" stroke-opacity=".22" stroke-width="1.5" stroke-dasharray="5 12"/></svg></div>
<div class="hx-layer" data-depth="16"><div class="hx-win">{f_html}<svg class="hx-wave" viewBox="0 0 1200 220" preserveAspectRatio="none"><path d="M0 70 C200 20 380 30 600 90 S1000 150 1200 60 L1200 110 C1000 190 800 160 600 140 S200 70 0 120 Z" fill="#fefefe"/><path d="M0 112 C200 64 380 74 600 132 S1000 192 1200 104 L1200 150 C1000 225 800 200 600 182 S200 112 0 160 Z" fill="#9abc05"/></svg></div></div>
<div class="hx-layer" data-depth="36"><span class="sprout" style="left:-2%;top:46%">{sp}</span><span class="sprout" style="right:-1%;top:66%;animation-delay:-3.5s">{ic(I["sprout"],26,"#3f7d16")}</span><span class="sprout" style="left:14%;top:8%;animation-delay:-5s">{ic(I["leaf"],22,"#3f7d16")}</span></div>
<div class="hx-cap">{caps}</div>
<div class="hx-layer" data-depth="44"><span class="fc" style="left:-16%;top:18%;animation-delay:0s,.9s"><i>{ic(I["check"],16)}</i>Site assessment</span><span class="fc" style="right:-12%;top:40%;animation-delay:-2s,1.1s"><i>{ic(I["cal"],16)}</i>Production calendar</span><span class="fc" style="left:-6%;bottom:16%;animation-delay:-4s,1.3s"><i>{ic(I["chart"],16)}</i>Field report</span></div>
</div></div>
<svg class="furrows" viewBox="0 0 1440 140" preserveAspectRatio="none" aria-hidden="true"><path d="M0 120 C360 70 1080 70 1440 120"/><path d="M0 132 C360 92 1080 92 1440 132" style="animation-delay:.2s"/><path d="M0 104 C360 46 1080 46 1440 104" style="animation-delay:.4s"/></svg></section>
<div class="tick" aria-hidden="true"><div>{''.join('<span>' + ''.join(f'{t}<b></b>' for t in ['Feasibility and site assessment','Farm layout and master planning','Production planning','Crop care and monitoring','Harvest coordination','Farm operations and SOPs','Reporting and performance review']) + '</span>' for _ in range(2))}</div></div>'''


REEL = [('women-planting-cassava','Planting'),('green-maize-field','Maize'),('fish-pond','Aquaculture'),('sweet-potato-crates-on-truck','Harvest logistics'),('poultry-house-laying-hens','Poultry'),('greenhouse-lettuce-harvest','Protected crops'),('maize-field-access-path','Field access'),('grain-sacks-store','Storage'),('young-cattle-at-feeding-rail','Livestock'),('aerial-farmland-and-trees','Farm planning')]
STORY_IMGS = [('tractor-ploughing-field-at-sunset','Build.','Farm Setup and Development','From site assessment and layout to infrastructure, water and operational readiness.','farm-setup'),
 ('field-worker-harvesting','Produce.','Agricultural Production','Planning, field operations, crop care, monitoring and harvest coordination, done on time.','production'),
 ('cassava-farmer-in-field','Manage.','Farm Management','Operations, people, inputs, records and performance, under structured reporting.','farm-management')]
def story():
    words = ''.join(f'<li data-k="{i}"{" class=on" if i==0 else ""}>{w}</li>' for i,(n,w,t,d,k) in enumerate(STORY_IMGS))
    txt = ''.join(f'<div data-k="{i}"{" class=on" if i==0 else ""}><h3 style="color:#fff">{t}</h3><p>{d}</p><a class="link" href="#{k}" style="color:#fff;margin-top:12px">Explore</a></div>' for i,(n,w,t,d,k) in enumerate(STORY_IMGS))
    ims = ''.join(f'<div data-k="{i}"{" class=on" if i==0 else ""}>{img(n, "", "(max-width:760px) 260px, 560px")}</div>' for i,(n,w,t,d,k) in enumerate(STORY_IMGS))
    return f'''<section class="story" data-n="3" aria-label="Build, produce, manage"><div class="story-pin"><div class="w story-g">
<div><p class="eyebrow">Three pillars, one partner</p><ol class="sw">{words}</ol><div class="st">{txt}</div><div class="sbar" aria-hidden="true"><i></i></div></div>
<div class="sm" aria-hidden="true"><svg class="hx-ring spin" viewBox="0 0 560 620"><polygon points="280,4 548,159 548,461 280,616 12,461 12,159" fill="none" stroke="#9abc05" stroke-width="2"/></svg><div class="hx-win">{ims}</div></div>
</div></div></section>'''
def bigtext(words):
    seq = ''.join(f'<span>{w}</span>' for w in words*3)
    return f'<div class="big" aria-hidden="true"><div>{seq}</div></div>'

def page(id, title, desc, body, group=''):
    g = f' data-group="{group}"' if group else ''
    on = ' on' if id == 'home' else ''
    hid = '' if id == 'home' else ' hidden'
    return f'<main class="page{on}" id="p-{id}" data-title="{html.escape(title)}" data-desc="{html.escape(desc)}"{g}{hid}>{body}</main>\n'

P = []
# HOME
P.append(page('home','Viverst Farm | Farm Setup, Agricultural Production and Farm Management','Viverst Farm helps individuals, businesses and institutions set up farms, run agricultural production and manage farm operations through practical planning, supervision and reporting.', hero_home() + f'''
<section class="band"><div class="w g2" style="align-items:end"><h2 class="rv l">Agricultural support at every stage.</h2><div class="rv r"><p class="lede">Whether you are starting a new farm, need support with production or want a more structured approach to running an existing operation, Viverst Farm provides services built around the practical needs of agricultural businesses.</p><p class="muted" style="margin-top:16px">Farms need more than land or inputs. They need planning, timely execution, sound management and consistent monitoring.</p></div></div></section>
{story()}{bigtext(["Build","Produce","Manage"])}
<section class="band tight"><div class="w">{head("What we do","Three ways we work with your farm",right='<a class="link" href="#services">See all services</a>')}
<div class="g3 stg">{service_card("farm-setup",0)}{service_card("production",0)}{service_card("farm-management",0)}</div>
<a class="row rv" href="#advisory" style="margin-top:20px;background:var(--cream2);padding:24px 28px"><span><strong>Advisory and Training.</strong> Farm assessments, technical guidance, farm health checks and practical training for farmers, teams and institutions.</span><b>Learn more</b><span aria-hidden="true">→</span></a></div></section>
<section class="band cream"><div class="w g2" style="align-items:start"><div class="rv l">{eyebrow("Not sure where to start?")}<h2>Which service do I need?</h2><p class="lede" style="margin-top:16px">Pick the line that sounds like you. If none fits, tell us about the farm and we will point you the right way. No specialist knowledge needed.</p><div class="btns" style="margin-top:26px">{btn("#request-assessment","Tell us about your farm","inkb")}</div></div>{helper()}</div></section>
<section class="band"><div class="w">{head("Who we work with","From first-time landowners to institutions")}
<div class="g5 stg">{''.join(f'<div class="tile"><span class="hexi">{ic(I[i])}</span><h3 style="font-size:17.5px">{t}</h3><p>{d}</p></div>' for i,t,d in AUD)}</div></div></section>
<section class="band dark" id="home-how"><div class="w">{head("How we work","A clear process, from first call to report",right='<a class="link" href="#how-we-work" style="color:#fff">See how we work</a>')}{flow(FLOW5)}</div></section>
<section class="band"><div class="w g2">{slides([("centre-pivot-irrigation","Centre-pivot irrigation over a green crop"),("green-maize-field","Healthy maize field"),("fish-pond","Fish in an aquaculture pond")],"clamp(360px,44vw,580px)")}<div>{f'<div class="rv">{eyebrow("Why Viverst Farm")}<h2>Practical, accountable, commercially aware.</h2></div>'}<div style="margin-top:26px">{why()}</div></div></div></section>
<section class="band" style="padding-top:0"><div class="w">{head("What we support","Across crops, protected cultivation and livestock",right='<p class="muted" style="max-width:38ch;font-size:14.5px">Verified project stories will appear here as clients approve them.</p>')}{mosaic()}</div><div style="margin-top:clamp(40px,5vw,64px)">{reel(REEL)}</div></section>
<section class="band dark" style="background:var(--ink)"><div class="w g2"><div class="rv l">{eyebrow("Viverst Farm Training")}<h2>Practical agricultural training for better farm decisions.</h2><p class="lede" style="margin-top:18px">Courses, workshops and field demonstrations for farmers, farm teams, agribusiness owners and institutions, grounded in real farm operations.</p><div class="btns" style="margin-top:28px">{btn("#training","Explore Training")}<a class="btn ghost" href="#request-assessment" data-service="advisory">Request Custom Training</a></div></div>
<div class="clip rv r" style="height:clamp(300px,34vw,440px)">{slides([("woman-planting-seedling","Farmer planting a seedling during a field session"),("farm-training-nursery-bed","Trainee working seedlings into a prepared bed")],"100%",inner=True)}</div></div></section>
''' + ctaband('Have land, an existing farm or a production requirement?','Tell us about your project. Share the location, size, production type and the kind of support you need. We will review it and advise on the right next step.','maize-field-access-path',btn('#request-assessment','Discuss Your Farm Project'),f'<a class="btn ghost" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a>')))

# ABOUT
P.append(page('about','About Viverst Farm | Part of Viverst','Viverst Farm is the farm development, production and management arm of Viverst, helping farms in Nigeria become productive, well-managed operations.',
 phero([('Home','#'),('About','')],'Farms that are planned, run and measured properly.','Viverst Farm is the farm production, development and management arm of Viverst. We help individuals, landowners, businesses and institutions establish productive farms, manage existing operations and deliver production in an organised, measurable and commercially aware way.','field-team-at-work','Farm team at work in the field',btn('#services','Explore Our Services')+btn('#how-we-work','How we work','ghost',arrow=False)) + f'''
<section class="band"><div class="w g2" style="align-items:start"><div class="rv l">{eyebrow("The problem we address")}<h2>Land and inputs are only the start.</h2></div><div class="rv r"><p class="lede">Many farms struggle not because the land is poor, but because planning is thin, activities happen late, nobody is clearly responsible and nothing is measured. Farms need planning, timely execution, sound management and consistent monitoring.</p><p class="muted" style="margin-top:16px">That is the work we do: we plan farm operations, coordinate production activities, supervise field work and report on progress, so owners can make decisions on facts rather than guesses.</p></div></div></section>
<section class="band dark"><div class="w g2" style="align-items:stretch">
<div class="tile rv l" style="padding:36px"><p class="eyebrow">Vision</p><p style="font:600 clamp(22px,2.2vw,28px)/1.35 var(--serif)">A future where farms are productive, professionally managed and equipped to create lasting value for people, businesses and communities.</p></div>
<div class="tile rv r" style="padding:36px"><p class="eyebrow">Mission</p><p style="font:600 clamp(22px,2.2vw,28px)/1.35 var(--serif)">To help individuals, businesses and institutions establish, operate and improve productive farms through practical farm development, agricultural production, professional management and accessible, skills-based training.</p></div></div></section>
<section class="band"><div class="w">{head("Our approach","Responsible, practical and commercially aware")}
<div class="g4 stg">{''.join(f'<div class="tile"><span class="hexi">{ic(I[i])}</span><h3 style="font-size:18px">{t}</h3><p>{d}</p></div>' for i,t,d in [("field","Practical first","We work from your land, budget and real farm conditions, not from a template."),("users","Clear responsibilities","Every engagement defines what we do, what you provide and what partners deliver."),("leaf","Responsible practice","Safe input handling, soil and water care, and approved products applied by trained people."),("chart","Honest about outcomes","We report on agreed indicators and never promise guaranteed yields, income or returns.")])}</div></div></section>
<section class="band cream"><div class="w g2">{slides([("sweet-potato-crates-on-truck","Crates of sweet potatoes loaded for transport"),("grain-sacks-store","Grain sacks in a store"),("vegetables-in-crates","Fresh vegetables in crates")],"clamp(320px,38vw,480px)","l")}<div class="rv r">{eyebrow("Part of Viverst")}<h2>A specialised business unit within a wider group.</h2><p class="lede" style="margin-top:18px">Viverst Farm sits alongside Viverst Agro. Where it is part of an agreement, farm production and harvest coordination can connect to Viverst Agro’s processing, packaging and distribution activities. Not every farm project includes these services.</p><div class="btns" style="margin-top:26px"><a class="btn inkb" href="https://agro.viverst.com" rel="noopener">Visit Viverst Agro {ARROW}</a><a class="btn ghost" href="https://viverst.com" rel="noopener">Viverst.com</a></div></div></div></section>
''' + ctaband('Let’s talk about your farm.','Tell us what you have and what you want to achieve. We will review it and suggest the right next step.','tractor-preparing-land',btn('#request-assessment','Request a Farm Assessment'),btn('#contact','Contact us','ghost',arrow=False))))

# SERVICES overview
EXTRA = {'farm-setup':('tractor-preparing-land','Tractor preparing land for planting'),'production':('seedlings-in-seed-tray','Young seedlings in a seed tray'),'farm-management':('field-team-at-work','Farm team at work in the field'),'advisory':('woman-planting-seedling','Farmer planting a seedling')}
def pillar_block(k, flip):
    s = SERVICES[k]
    pic = slides([(s["image"], s["alt"]), EXTRA[k]], 'clamp(300px,34vw,460px)', "r" if flip else "l")
    txt = f'''<div class="rv {"l" if flip else "r"}"><b style="font:700 18px var(--serif);color:var(--lime-t)">{s["n"]}</b><h2 style="margin-top:8px;font-size:clamp(28px,3vw,40px)">{s["name"]}</h2><p class="lede" style="margin-top:14px">{s["one"]}</p>
<div class="split" style="margin-top:24px"><div>{f"<h3 style='font-size:16px;margin-bottom:12px'>Activities include</h3>"}{ticks([t for t,_ in s["inc"][:5]])}</div><div><h3 style="font-size:16px;margin-bottom:12px">Suits</h3>{ticks(s["who"][:3])}</div></div>
<div class="btns" style="margin-top:28px"><a class="btn" href="#request-assessment" data-service="{k}">{s["cta"]} {ARROW}</a><a class="btn ghost" href="#{k}">Service details</a></div></div>'''
    return f'<section class="band{" cream2" if flip else ""}"><div class="w g2">{txt + pic if flip else pic + txt}</div></section>'
P.append(page('services','Farm Services | Farm Setup, Production and Farm Management | Viverst Farm','Compare Viverst Farm’s services: farm setup and development, agricultural production, farm management, and advisory and training. Find the right route for your land or farm.',
 phero([('Home','#'),('Services','')],'Services that take a farm from idea to operation.','Four service areas, each with a clear scope. We publish only services we deliver directly or through named, vetted partners, and we tell you which is which.','aerial-farmland-and-trees','Aerial view of farmland and trees',btn('#request-assessment','Request a Farm Assessment')+'<a class="btn ghost" href="#" data-jump="which">Which service do I need?</a>') +
 ''.join(pillar_block(k, i % 2 == 1) for i, k in enumerate(SERVICES)) + f'''
<section class="band cream" id="which"><div class="w g2" style="align-items:start"><div class="rv l">{eyebrow("Which service do I need?")}<h2>Start from your situation.</h2><p class="lede" style="margin-top:16px">Not sure? Choose “I am not sure yet” on the enquiry form and we will guide you.</p></div>{helper()}</div></section>''' + ctaband('Ready to discuss your farm?','Share the basics and we will come back to you with the right next step.','seedlings-in-seed-tray',btn('#request-assessment','Request a Farm Assessment'),f'<a class="btn ghost" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a>'), group='services'))

# SERVICE DETAIL pages
for k, s in SERVICES.items():
    others = ''.join(f'<a class="row" href="#{o}"><span><strong>{SERVICES[o]["name"]}</strong></span><span class="arr" aria-hidden="true" style="flex:none">→</span></a>' for o in SERVICES if o != k)
    body = phero([('Home','#'),('Services','#services'),(s['name'].replace('&amp;','&amp;'),'')], s['name'], s['problem'], s['hero'], s['hero_alt'], f'<a class="btn" href="#request-assessment" data-service="{k}">{s["cta"]} {ARROW}</a><a class="btn ghost" href="#" data-jump="inc-{k}">What’s included</a>') + f'''
<section class="band tight"><div class="w g2" style="align-items:start"><div class="rv l">{eyebrow("Who it is for")}<h2 style="font-size:clamp(28px,3vw,40px)">Built for people who need this done properly.</h2></div><div class="rv r">{ticks(s["who"])}</div></div></section>
<section class="band cream2" id="inc-{k}"><div class="w">{head("What is included","The work, grouped",s["one"])}
<div class="inc stg">{''.join(f'<div><h3 style="font-size:18px">{t}</h3><p>{d}</p></div>' for t,d in s["inc"])}</div>
<p class="muted rv" style="margin-top:18px;font-size:14.5px">Each engagement is scoped to your needs. You do not have to take every item above.</p></div></section>
<section class="band"><div class="w split">
<div class="panel rv l"><h3>What we will need from you</h3>{ticks(s["need"])}<p class="muted" style="margin-top:18px;font-size:14.5px">Don’t have all of this? Send what you have. “Not sure yet” is a fine answer.</p></div>
<div class="panel c rv r"><h3>What you may receive</h3>{ticks(s["outputs"])}</div></div></section>
<section class="band dark"><div class="w">{head("How the engagement works","From your enquiry to agreed work")}
<ol class="steps stg"><li><strong>Enquiry review</strong><p>We review what you send and follow up for anything missing.</p></li><li><strong>Call or site visit</strong><p>A consultation or site assessment where it is needed.</p></li><li><strong>Scoped proposal</strong><p>Deliverables, responsibilities, timeline, exclusions and terms.</p></li><li><strong>Delivery and reporting</strong><p>Agreed work carried out, supervised and reported on.</p></li></ol></div></section>
<section class="band tight"><div class="w g2" style="align-items:start"><div class="rv l">{eyebrow("Boundaries and dependencies")}<h2 style="font-size:clamp(26px,2.8vw,36px)">What is quoted separately, and what results depend on.</h2></div>
<div class="note rv r">{ic(I["info"],22,"#8a6d00")}<ul class="ticks" style="gap:10px">{''.join(f"<li>{b}</li>" for b in s["bounds"])}</ul></div></div></section>
<section class="band cream2" style="padding-top:clamp(56px,7vw,90px)"><div class="w g2" style="align-items:start"><div class="rv l">{eyebrow("Other services")}<h2 style="font-size:clamp(26px,2.8vw,36px)">Need something else?</h2></div><div class="rows stg">{others}</div></div></section>
''' + ctaband(f'{s["cta"]}.', 'Tell us about the farm, the land or the requirement. The form only asks the questions relevant to this service.', s['image'], f'<a class="btn" href="#request-assessment" data-service="{k}">{s["cta"]} {ARROW}</a>', f'<a class="btn ghost" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a>')
    P.append(page(k, f'{s["name"].replace("&amp;","&")} | Viverst Farm', s['one'] + ' Viverst Farm, Nigeria.', body, group='services'))

# HOW WE WORK
STAGES = [('Discover','Understand your goals, farm status, location, size and key constraints.','Initial enquiry review'),('Assess','Review the information and arrange a site visit or technical assessment where needed.','Assessment notes and requirements'),('Plan','Define scope, activities, resources, responsibilities, timeline and commercial terms.','Project proposal or work plan'),('Mobilise','Confirm agreements, schedule resources, prepare the site or operations and assign responsibilities.','Mobilisation plan'),('Deliver and monitor','Carry out agreed work, supervise operations and track activities.','Progress updates and field records'),('Review','Evaluate agreed results, issues, next steps and possible improvements.','Completion or periodic report')]
FAQ = [('Do I need to know which service I need?','No. Choose “I am not sure yet” on the enquiry form and describe your situation. We will suggest the right route.'),('Do you guarantee yields or returns?','No. Outcomes depend on location, enterprise, inputs, weather, management and the agreed scope. We plan carefully, supervise closely and report honestly against agreed indicators.'),('How much does it cost?','Every engagement is scoped and quoted after we understand the farm. Your proposal sets out deliverables, responsibilities, timeline, exclusions and commercial terms.'),('Will you visit the site?','Where it is needed, yes. A site visit or technical assessment is part of the Assess stage.'),('Can you work with my existing staff?','Yes. Farm Management can be full or partial, and we can supervise and support your current team.'),('Where do you work?','Tell us where your farm is. We will confirm whether and how we can support it before any commitment.')]
def faq(items): return '<div class="faq stg">' + ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in items) + '</div>'
P.append(page('how-we-work','How We Work | Viverst Farm','How a Viverst Farm engagement works: discover, assess, plan, mobilise, deliver and monitor, then review, with clear outputs at every stage.',
 phero([('Home','#'),('How we work','')],'A clear process, with something to show at every stage.','From your first enquiry to periodic reports, every stage has a defined purpose and an output you can see.','soil-check-by-hand','Hand checking a soil sample',btn('#request-assessment','Request a Farm Assessment')) + f'''
<section class="band cream2"><div class="w"><ol class="tl">{''.join(f'<li class="rv" style="--i:0"><span class="n">{i+1}</span><div><h3>{t}</h3><p>{d}</p></div><div class="out"><b>Possible output</b>{o}</div></li>' for i,(t,d,o) in enumerate(STAGES))}</ol></div></section>
<section class="band"><div class="w split">
<div class="panel rv l"><h3>What your proposal sets out</h3>{ticks(["Deliverables and activities","Who does what: Viverst, you and any partners","Timeline and milestones","Exclusions and items quoted separately","Commercial terms"])}</div>
<div class="panel c rv r"><h3>How we report</h3>{ticks(["Field records and activity logs","Photo updates from the farm","Issue and risk log","Periodic reports against agreed indicators"])}</div></div></section>
<section class="band" style="padding-top:0"><div class="w g2" style="align-items:start"><div class="rv l">{eyebrow("Questions")}<h2>Common questions</h2></div>{faq(FAQ)}</div></section>
''' + ctaband('Start with a conversation.','Share the basics of your farm or project. We will review it and come back to you.','green-maize-field',btn('#request-assessment','Request a Farm Assessment'),btn('#contact','Contact us','ghost',arrow=False))))

# PROJECTS
P.append(page('projects','Projects and Field Activities | Viverst Farm','Field activities and the kinds of farm work Viverst Farm supports, from land preparation to harvest. Verified project stories are published with client permission.',
 phero([('Home','#'),('Projects','')],'Projects and field activities.','We publish project stories only when they are verified and the client has approved what we show. Until then, here is the range of work we support.','tractor-preparing-land','Tractor preparing land for planting',btn('#request-assessment','Discuss Your Farm Project')) + f'''
<section class="band"><div class="w">{head("What we support","Across crops, protected cultivation and livestock")}{mosaic()}</div></section>
<section class="band cream2"><div class="w g2" style="align-items:start"><div class="rv l">{eyebrow("How we document projects")}<h2>Every project story will show the same facts.</h2><p class="lede" style="margin-top:16px">So you can compare like with like, and so nothing is claimed that is not on record.</p></div>
<div class="panel rv r">{ticks(["Project title and service type","Location, at a level the client approves","Crop or enterprise","Period and scope","Work completed","Measurable outcomes, only where documented","Photos with captions, published with permission"])}</div></div></section>
''' + ctaband('Could your farm be our next project?','Tell us about the land, the farm or the production requirement.','vegetables-in-crates',btn('#request-assessment','Discuss Your Farm Project'),f'<a class="btn ghost" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a>')))

# TRAINING
THEMES = [('field','Farm establishment','Farm planning, enterprise selection, site assessment, layout, infrastructure and operational readiness.'),('sprout','Crop production','Production planning, variety selection, nursery and planting, soil health, nutrients, irrigation, pest and disease management.'),('chart','Farm management','Budgeting, record keeping, labour and input planning, inventory, field supervision and performance review.'),('sun','Climate-smart agriculture','Weather-informed decisions, water management, soil conservation, resilient practices and risk planning.'),('crate','Agribusiness and value chain','Business models, cost of production, aggregation, post-harvest handling, storage, packaging and market readiness.'),('cpu','Agricultural technology','Digital farm records, farm apps, remote sensing and practical use of data and AI tools in agriculture.')]
WHO_T = [('sprout','Aspiring and new farmers','A clear, practical route into agriculture.'),('field','Smallholder and commercial farmers','Better methods, records and problem solving.'),('chart','Farm owners and operators','Systems, cost awareness and management capability.'),('users','Supervisors and field staff','Role-specific skills, procedures and safety.'),('grad','Students and graduates','Applied learning and field exposure.'),('inst','Institutions and companies','Customised training for a group or programme.')]
P.append(page('training','Agricultural Training | Viverst Farm Training','Practical agricultural training from Viverst Farm: workshops, field practicals, live online sessions and custom programmes for farmers, farm teams and institutions.',
 phero([('Home','#'),('Training','')],'Practical agricultural training for better farm decisions.','Courses, workshops and field demonstrations grounded in real farm operations, for farmers, farm teams, agribusiness owners and institutions.','farm-training-nursery-bed','Trainee working seedlings into a prepared bed','<a class="btn" href="#" data-jump="programmes">Explore Training ' + ARROW + '</a><a class="btn ghost" href="#" data-jump="training-org">Request Custom Training</a>') + f'''
<section class="band tight" style="padding-bottom:0"><div class="w rv">{TNAV}</div></section>
<section class="band"><div class="w">{head("Who we train","Beginners to experienced operators")}
<div class="g3 stg">{''.join(f'<div class="tile"><span class="hexi">{ic(I[i])}</span><h3 style="font-size:18px">{t}</h3><p>{d}</p></div>' for i,t,d in WHO_T)}</div></div></section>
<section class="band cream2" id="programmes"><div class="w g2" style="align-items:start"><div class="rv l">{eyebrow("Programmes")}<h2>Find a course, or register your interest.</h2><p class="lede" style="margin-top:16px">Browse the course catalogue, or register your interest and we will tell you when dates, formats and fees are confirmed for the areas you choose.</p><div class="btns" style="margin-top:24px"><a class="btn inkb" href="#training-courses">Browse courses {ARROW}</a><a class="btn ghost" href="#training-calendar">Training calendar</a></div></div>
<div class="panel rv r"><form class="form" data-form="ti-done" id="ti" data-subject="Training interest"><div class="fgrid">
<div class="f"><label for="ti-name">Full name</label><input id="ti-name" name="name" autocomplete="name" required><span class="err">Please enter your name.</span></div>
<div class="f"><label for="ti-phone">Phone or WhatsApp</label><input id="ti-phone" name="phone" type="tel" autocomplete="tel" required><span class="err">Please enter a phone number we can reach.</span></div>
<div class="f full"><label for="ti-email">Email address</label><input id="ti-email" name="email" type="email" autocomplete="email" required><span class="err">Please enter a valid email address.</span></div>
<div class="f full"><label for="ti-area">Area of interest</label><select id="ti-area" name="area" required><option value="">Choose one</option>{''.join(f"<option>{t}</option>" for _,t,_ in THEMES)}<option>Not sure yet</option></select><span class="err">Please choose an area.</span></div>
<div class="f full"><label for="ti-format">Preferred format <small>(optional)</small></label><select id="ti-format" name="format"><option value="">No preference</option><option>In-person workshop</option><option>Field practical</option><option>Live online</option><option>Blended</option></select></div>
<label class="chk f full"><input type="checkbox" required><span>I agree to be contacted about Viverst Farm Training, in line with the <a href="#privacy">privacy policy</a>.</span><span class="err">Please tick to continue.</span></label>
</div><button class="btn" type="submit">Register interest {ARROW}</button></form>
<div class="done" id="ti-done" role="status"><h3>Nearly done. Press Send.</h3><p class="muted" style="margin-top:8px">Your reference</p><span class="ref"></span><p class="muted" style="max-width:52ch;margin:10px auto 0">Your email app has opened with your details filled in. Press Send to deliver it to {EMAIL}. If it did not open, send it another way:</p><div class="btns sendvia" style="justify-content:center;margin-top:16px"><a class="btn" data-mail href="mailto:{EMAIL}">Open email {ARROW}</a><a class="btn ghost" data-wa href="https://wa.me/2349060342734" target="_blank" rel="noopener">Send on WhatsApp</a></div><p class="muted">We will contact you when programmes in your area of interest are confirmed.</p><button class="btn ghost" type="button" data-again style="margin-top:18px">Register another person</button></div></div></div></section>
<section class="band"><div class="w">{head("Training areas","What our programmes will cover","Topics are confirmed against approved facilitators and delivery capacity before they are published.")}
<div class="g3 stg">{''.join(f'<div class="tile"><span class="hexi">{ic(I[i])}</span><h3 style="font-size:18px">{t}</h3><p>{d}</p></div>' for i,t,d in THEMES)}</div></div></section>
<section class="band dark"><div class="w">{head("How learning works","From finding a programme to completion")}{flow([("Discover","Find a programme that fits your goals."),("Register","Register online or through your organisation."),("Confirmation","Receive dates, venue or link and what to bring."),("Participate","Join sessions and field practicals."),("Complete","Finish required activities and receive any applicable recognition.")])}</div></section>
<section class="band"><div class="w g2"><div class="rv l">{eyebrow("Delivery formats")}<h2>Learn in the way that fits your team.</h2><div style="margin-top:24px">{ticks(["In-person classroom or workshop training","Practical field training and farm demonstrations","Live online sessions and webinars","Blended programmes: online learning plus field practice","Customised programmes for organisations and groups"])}</div></div>
<div class="clip rv r" style="height:clamp(320px,36vw,480px)">{img("greenhouse-lettuce-harvest","Worker holding a crate of greenhouse lettuce",px=8,style="height:116%")}</div></div></section>
<section class="band cream" id="training-org"><div class="w g2"><div class="rv l">{eyebrow("For organisations")}<h2>Training designed around your group.</h2><p class="lede" style="margin-top:16px">For companies, cooperatives, institutions and development programmes. Tell us the topic, the number of participants, the location and your preferred format, and we will propose a programme.</p><div class="btns" style="margin-top:26px"><a class="btn" href="#training-organisations">Training for organisations {ARROW}</a></div></div>
<div class="rv r">{eyebrow("Why Viverst Farm Training")}{ticks(["Practical relevance: built around real farm decisions","Field-informed instruction, with time on a farm where the format allows","Connected to the farm services we deliver every day"])}</div></div></section>
<section class="band"><div class="w g2" style="align-items:start"><div class="rv l">{eyebrow("Questions")}<h2>Training FAQs</h2></div>{faq([("How do I find a course?","Browse the course catalogue or the training calendar. Each course shows its format, level, dates, location and fee status."),("Do I need farming experience?","No. Programmes will be labelled by level, from complete beginners to experienced operators."),("Can you train our staff on site?","Yes. Request custom training with your location, team size and topic, and we will propose a programme."),("Will I receive a certificate?","Where a programme includes completion recognition, its details will be listed with the programme.")])}</div></section>
''', group='training'))

# CONTACT
P.append(page('contact','Contact Viverst Farm | Email, Phone and WhatsApp','Contact Viverst Farm by email, phone or WhatsApp, or send a short message. Tell us where your farm is and we will confirm how we can support it.',
 phero([('Home','#'),('Contact','')],'Talk to Viverst Farm.','Send a short message, call or chat on WhatsApp. For a full project enquiry, use the Request Assessment form so we have the details we need.','greenhouse-specialist-at-work','Farm specialist checking crops in a greenhouse',btn('#request-assessment','Request a Farm Assessment')+f'<a class="btn ghost" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a>') + f'''
<section class="band"><div class="w g2" style="align-items:start">
<div class="rv l"><div class="contact-list stg">
<a href="mailto:{EMAIL}"><span class="hexi" style="margin:0;flex:none">{ic(I["mail"])}</span><span><b>Email</b><span>{EMAIL}</span></span></a>
<a href="tel:{PHONE_T}"><span class="hexi" style="margin:0;flex:none">{ic(I["phone"])}</span><span><b>Phone</b><span>{PHONE}</span></span></a>
<a href="{WA}" target="_blank" rel="noopener"><span class="hexi" style="margin:0;flex:none">{ic(I["chat"])}</span><span><b>WhatsApp</b><span>{PHONE}</span></span></a>
<div><span class="hexi" style="margin:0;flex:none">{ic(I["pin"])}</span><span><b>Where we work</b><span>Tell us where your farm is. We will confirm whether and how we can support it before any commitment.</span></span></div></div>
<p class="muted" style="margin-top:20px;font-size:14.5px">Part of <a href="https://viverst.com">Viverst</a> · Related: <a href="https://agro.viverst.com">Viverst Agro</a></p></div>
<div class="panel rv r"><h3>Send a message</h3><form class="form" data-form="ct-done" id="ct" data-subject="Website message"><div class="fgrid">
<div class="f"><label for="ct-name">Full name</label><input id="ct-name" autocomplete="name" required><span class="err">Please enter your name.</span></div>
<div class="f"><label for="ct-phone">Phone or WhatsApp</label><input id="ct-phone" type="tel" autocomplete="tel" required><span class="err">Please enter a phone number we can reach.</span></div>
<div class="f full"><label for="ct-email">Email address</label><input id="ct-email" type="email" autocomplete="email" required><span class="err">Please enter a valid email address.</span></div>
<div class="f full"><label for="ct-msg">Message</label><textarea id="ct-msg" required placeholder="How can we help?"></textarea><span class="err">Please write a short message.</span></div>
<label class="chk f full"><input type="checkbox" required><span>I agree to be contacted about my enquiry, in line with the <a href="#privacy">privacy policy</a>.</span><span class="err">Please tick to continue.</span></label>
</div><button class="btn" type="submit">Send message {ARROW}</button></form>
<div class="done" id="ct-done" role="status"><h3>Nearly done. Press Send.</h3><p class="muted" style="margin-top:8px">Your reference</p><span class="ref"></span><p class="muted" style="max-width:52ch;margin:10px auto 0">Your email app has opened with your details filled in. Press Send to deliver it to {EMAIL}. If it did not open, send it another way:</p><div class="btns sendvia" style="justify-content:center;margin-top:16px"><a class="btn" data-mail href="mailto:{EMAIL}">Open email {ARROW}</a><a class="btn ghost" data-wa href="https://wa.me/2349060342734" target="_blank" rel="noopener">Send on WhatsApp</a></div><p class="muted">A member of the team will get back to you.</p><button class="btn ghost" type="button" data-again style="margin-top:18px">Send another message</button></div></div></div></section>'''))

# REQUEST ASSESSMENT
STATES = ['Abia','Adamawa','Akwa Ibom','Anambra','Bauchi','Bayelsa','Benue','Borno','Cross River','Delta','Ebonyi','Edo','Ekiti','Enugu','FCT (Abuja)','Gombe','Imo','Jigawa','Kaduna','Kano','Katsina','Kebbi','Kogi','Kwara','Lagos','Nasarawa','Niger','Ogun','Ondo','Osun','Oyo','Plateau','Rivers','Sokoto','Taraba','Yobe','Zamfara']
def sel(id, label, opts, req=True, hint='', data_req=False):
    r = ' data-req' if data_req else (' required' if req else '')
    return f'<div class="f"><label for="{id}">{label}{"" if req or data_req else " <small>(optional)</small>"}</label><select id="{id}"{r}><option value="">Choose one</option>{"".join(f"<option>{o}</option>" for o in opts)}</select>{f"<span class=hint>{hint}</span>" if hint else ""}<span class="err">Please choose an option.</span></div>'
def txt(id, label, req=True, typ='text', ac='', ph='', full=False, data_req=False):
    r = ' data-req' if data_req else (' required' if req else '')
    acs = f' autocomplete="{ac}"' if ac else ''
    phs = f' placeholder="{ph}"' if ph else ''
    opt = '' if req or data_req else ' <small>(optional)</small>'
    fl = ' full' if full else ''
    return f'<div class="f{fl}"><label for="{id}">{label}{opt}</label><input id="{id}" type="{typ}"{acs}{phs}{r}><span class="err">Please fill this in.</span></div>'
COND = {
 'farm-setup': ('Farm setup details', sel('c1-secured','Is the land already secured?',['Yes','In progress','Not yet','Not sure'],data_req=True)+sel('c1-water','Water availability on or near the site',['Borehole or well','River or stream nearby','Rain-fed only','No reliable water','Not sure'],data_req=True)+'<fieldset class="f full"><legend>Which support do you need? <small>(choose any)</small></legend><div class="opts"><label><input type="checkbox"> Assessment</label><label><input type="checkbox"> Planning and layout</label><label><input type="checkbox"> Infrastructure</label><label><input type="checkbox"> Full setup</label><label><input type="checkbox"> Not sure yet</label></div></fieldset>'),
 'production': ('Production details', txt('c2-crop','Crop or enterprise',data_req=True,ph='e.g. maize, tomatoes, or “not decided”')+txt('c2-area','Production area',req=False,ph='e.g. 5 hectares')+sel('c2-stage','Current production stage',['Not started','Land prepared','Planted','In season','Harvest approaching','Not sure'],data_req=True)+txt('c2-activity','Activity you need help with',data_req=True,ph='e.g. planting supervision, pest control, harvest')),
 'farm-management': ('Farm management details', sel('c3-active','Is the farm currently active?',['Yes','Partly','No, not yet'],data_req=True)+sel('c3-level','Level of support you want',['Full management','Partial support','Not sure yet'],data_req=True)+txt('c3-current','Current management arrangement',req=False,full=True,ph='e.g. owner-managed with 3 staff, or a farm manager on site')),
 'advisory': ('Advisory or training details', txt('c4-topic','Topic',data_req=True,ph='e.g. farm health check, record keeping, crop production')+txt('c4-people','Number of participants',req=False,typ='number')+sel('c4-format','Preferred delivery format',['On site at our farm or venue','Field practical','Live online','Blended','Not sure'],data_req=True)),
}
cond_html = ''.join(f'<div class="cond fgrid" data-when="{k}" style="gap:18px"><h3 class="full" style="grid-column:1/-1">{t}</h3>{h}</div>' for k, (t, h) in COND.items())
P.append(page('request-assessment','Request a Farm Assessment | Viverst Farm','Tell us about your land, farm or production requirement. The Viverst Farm enquiry form asks only the questions relevant to the service you choose.',
 f'''<header class="phero" style="padding-bottom:40px"><div class="w"><nav class="crumbs" aria-label="Breadcrumb"><a href="#">Home</a> <span aria-hidden="true">/</span> <span>Request Assessment</span></nav><h1 style="max-width:16ch"><span class="mask"><span>Tell us about your farm or project.</span></span></h1><p class="lede rv" style="margin-top:18px">It takes about five minutes. You only see the questions that apply to the service you choose, and “not sure yet” is always an acceptable answer.</p></div></header>
<section class="band" style="padding-top:20px"><div class="w" style="max-width:900px"><div class="panel rv">
<form class="form" data-form="rq-done" id="rq" data-subject="Farm assessment request">
<div class="fgrid">
{txt("rq-name","Full name",ac="name")}{txt("rq-org","Organisation or business name",req=False,ac="organization")}
{txt("rq-email","Email address",typ="email",ac="email")}{txt("rq-phone","Phone or WhatsApp number",typ="tel",ac="tel")}
<div class="f full"><label for="rq-service">I am enquiring about</label><select id="rq-service" required><option value="">Choose one</option><option value="farm-setup">Farm Setup</option><option value="production">Agricultural Production</option><option value="farm-management">Farm Management</option><option value="advisory">Advisory / Training</option><option value="other">Other / not sure yet</option></select><span class="err">Please choose a service.</span></div>
</div>
{cond_html}
<div class="fgrid">
<div class="f"><label for="rq-state">State</label><select id="rq-state" required><option value="">Choose a state</option>{"".join(f"<option>{s}</option>" for s in STATES)}<option>Outside Nigeria</option></select><span class="err">Please choose a state.</span></div>
{txt("rq-town","LGA and nearest town",ph="e.g. Ikorodu, Lagos")}
{sel("rq-status","Farm status",["Land available","Existing farm","Planned project","Institutional project","Other"])}
<div class="f"><label for="rq-size">Farm size <small>(if known)</small></label><div style="display:flex;gap:10px"><input id="rq-size" type="number" min="0" step="any" inputmode="decimal" placeholder="e.g. 10" style="flex:1"><select id="rq-unit" aria-label="Unit" style="width:46%"><option>hectares</option><option>acres</option><option>plots</option><option>Not sure yet</option></select></div></div>
<div class="f"><label for="rq-type">Production type</label><select id="rq-type" required><option value="">Choose one</option><option value="crop">Crop</option><option value="livestock">Livestock</option><option value="aquaculture">Aquaculture</option><option value="mixed">Mixed</option><option value="undecided">Not decided</option><option value="other">Other</option></select><span class="err">Please choose an option.</span></div>
<div class="f" id="rq-crops-wrap" hidden><label for="rq-crops">Main crops or enterprise <small>(optional)</small></label><input id="rq-crops" placeholder="e.g. cassava, maize, layers"></div>
<div class="f full"><label for="rq-need">What support do you need?</label><textarea id="rq-need" required placeholder="For example: “I have 10 hectares in Ogun State and want to know what can be developed” or “I need someone to supervise my maize farm this season.”"></textarea><span class="err">Please describe what you need, in your own words.</span></div>
{sel("rq-time","Preferred start or timeline",["As soon as possible","Within 3 months","3 to 6 months","Next planting season","Just exploring"],req=False)}
{sel("rq-budget","Approximate budget",["Under ₦5 million","₦5–20 million","₦20–50 million","Above ₦50 million","Prefer to discuss"],req=False,hint="Optional. It never blocks your enquiry.")}
<div class="f full note-f"><p class="hint" style="margin:0">Have a site plan, farm photos or a brief? You can attach them to the email that opens when you submit.</p></div>
<label class="chk f full"><input type="checkbox" required><span>I agree to Viverst Farm contacting me about this enquiry and storing my details as described in the <a href="#privacy">privacy policy</a>.</span><span class="err">Please tick to continue.</span></label>
</div>
<button class="btn" type="submit" style="justify-self:start">Submit enquiry {ARROW}</button>
</form>
<div class="done" id="rq-done" role="status"><h3 style="font-size:24px">Nearly done. Press Send.</h3><p class="muted" style="margin-top:8px">Your reference number</p><span class="ref"></span><p class="muted" style="max-width:52ch;margin:10px auto 0">Your email app has opened with your details filled in. Press Send to deliver it to {EMAIL}. If it did not open, send it another way:</p><div class="btns sendvia" style="justify-content:center;margin-top:16px"><a class="btn" data-mail href="mailto:{EMAIL}">Open email {ARROW}</a><a class="btn ghost" data-wa href="https://wa.me/2349060342734" target="_blank" rel="noopener">Send on WhatsApp</a></div><p class="muted" style="max-width:52ch;margin:0 auto">A member of the Viverst Farm team will review it and follow up for anything we need. Keep your reference handy if you contact us.</p><div class="btns" style="justify-content:center;margin-top:22px"><a class="btn" href="#how-we-work">See what happens next {ARROW}</a><button class="btn ghost" type="button" data-again>Submit another enquiry</button></div></div>
</div></div></section>'''))

# PRIVACY
P.append(page('privacy','Privacy Policy | Viverst Farm','How Viverst Farm collects, uses and protects personal information submitted through farm.viverst.com.',
 f'''<header class="phero" style="padding-bottom:30px"><div class="w"><nav class="crumbs" aria-label="Breadcrumb"><a href="#">Home</a> <span aria-hidden="true">/</span> <span>Privacy</span></nav><h1>Privacy policy</h1></div></header>
<section class="band" style="padding-top:20px"><div class="w"><div class="prose">
<h2>Who we are</h2><p>Viverst Farm is part of Viverst Global Limited. This policy explains how we handle personal information submitted through farm.viverst.com. Contact: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<h2>What we collect</h2><ul><li>Contact details you give us: name, organisation, email and phone or WhatsApp number.</li><li>Farm and project details you share, including location, size, production type and any documents you upload.</li><li>Your consent to be contacted, with the date and time it was given.</li><li>Basic, aggregated website analytics such as pages visited.</li></ul>
<h2>How we use it</h2><p>To respond to your enquiry, prepare proposals, deliver agreed services and training, and improve the website. We do not sell your personal information.</p>
<h2>Who we share it with</h2><p>Only with Viverst team members and vetted partners who need it to respond to or deliver your request, and with service providers who host our website and email under appropriate safeguards.</p>
<h2>How long we keep it</h2><p>For as long as needed to handle your enquiry or engagement, and as required by law.</p>
<h2>Your rights</h2><p>You can ask to access, correct or delete your information, or withdraw consent, by emailing <a href="mailto:{EMAIL}">{EMAIL}</a>. We handle personal data in line with the Nigeria Data Protection Act 2023.</p>
<h2>Changes</h2><p>We will post any updates on this page with a new effective date.</p>
</div></div></section>'''))


# ---------- TRAINING SUB-PAGES + INSIGHTS ----------
STATE = {'open':('open','Open for registration'),'soon':('soon','Coming soon'),'req':('req','On request'),'full':('full','Fully booked'),'closed':('closed','Registration closed')}
COURSES = [
 dict(slug='farm-planning-essentials',title='Farm Planning Essentials: From Land to Launch',theme='Farm establishment',mode='Blended',level='Beginner',dur='3 days plus 2 online sessions',date='March 2027',ord=1,loc='Ogun State and online',fee='Fee to be confirmed',state='open',img='maize-field-access-path',
   sum='Turn land and a farm idea into a realistic plan: enterprise choice, site needs, layout, budget and a first-season calendar.',
   who=['Landowners and aspiring farmers','New agribusiness owners','Anyone preparing to set up a farm'],
   out=['Assess whether land suits a chosen enterprise','Sketch a basic farm layout and phasing plan','Build a first-season calendar and starter budget','Know what to ask suppliers and contractors'],
   mods=['Choosing an enterprise and scale','Reading a site: access, water, soil, drainage','Layout and phasing','Budgets, inputs and labour','From plan to mobilisation']),
 dict(slug='crop-production-fundamentals',title='Crop Production Fundamentals',theme='Crop production',mode='In person',level='Beginner',dur='2 days with field practical',date='April 2027',ord=2,loc='Venue to be confirmed',fee='Fee to be confirmed',state='soon',img='field-worker-harvesting',
   sum='The core practices behind a good crop: planting, spacing, nutrients, water, weeds, pests and harvest timing.',
   who=['New and smallholder farmers','Farm staff moving into crop work'],
   out=['Plan planting and spacing for common crops','Recognise nutrient and water stress','Scout for pests and diseases and escalate correctly','Time harvest and reduce avoidable losses'],
   mods=['Land preparation and planting','Soil health and nutrients','Water and irrigation basics','Weeds, pests and diseases','Harvest and handling']),
 dict(slug='farm-records-and-budgeting',title='Farm Records and Budgeting',theme='Farm management',mode='Live online',level='Intermediate',dur='4 evening sessions of 2 hours',date='On request for groups',ord=5,loc='Online',fee='Fee to be confirmed',state='req',img='farm-records-on-laptop',
   sum='Set up simple records and a working budget so you can see costs, compare seasons and make decisions on facts.',
   who=['Farm owners and managers','Supervisors who keep farm records'],
   out=['Keep daily activity, input and labour records','Build an operating budget and track actuals','Work out cost per hectare or unit','Spot variances early and act on them'],
   mods=['Why records matter','Activity and input logs','Budgets and cost tracking','Reviewing a season']),
 dict(slug='safe-input-handling',title='Safe Handling of Farm Inputs',theme='Crop production',mode='Field practical',level='All levels',dur='1 day',date='May 2027',ord=3,loc='Venue to be confirmed',fee='Fee to be confirmed',state='full',img='seedlings-in-seed-tray',
   sum='Practical, safety-first handling, storage and application of fertilisers and approved crop protection products.',
   who=['Farm workers and supervisors','Anyone applying inputs on a farm'],
   out=['Read and follow product labels','Use protective equipment correctly','Store and dispose of inputs safely','Respond to spills and exposure'],
   mods=['Labels and safety data','Protective equipment','Storage, mixing and application','Spills, exposure and disposal']),
 dict(slug='climate-smart-farming',title='Climate-Smart Farming in Practice',theme='Climate-smart agriculture',mode='Blended',level='Intermediate',dur='2 weeks, part-time',date='June 2027',ord=4,loc='Online plus one field day',fee='Fee to be confirmed',state='soon',img='centre-pivot-irrigation',
   sum='Plan for changing rainfall and heat with better planting windows, water management, soil cover and weather-informed decisions.',
   who=['Commercial and smallholder farmers','Extension and programme staff'],
   out=['Adjust planting windows to local rainfall','Plan water use and soil cover','Use weather information in daily decisions','Build a simple farm risk plan'],
   mods=['Changing seasons and risk','Water management','Soil conservation and cover','Weather-informed decisions','Risk planning']),
 dict(slug='digital-tools-for-farms',title='Digital Tools for Farm Operations',theme='Agricultural technology',mode='Live online',level='Beginner',dur='3 sessions of 2 hours',date='January 2027',ord=0,loc='Online',fee='Fee to be confirmed',state='closed',img='greenhouse-seedling-tables',
   sum='Use phones, spreadsheets and farm apps for records, scheduling and reporting, with a practical look at data and AI tools.',
   who=['Farm owners and managers','Students and young professionals'],
   out=['Keep digital farm records','Schedule work and track tasks','Share simple progress reports','Judge where data and AI tools genuinely help'],
   mods=['Digital records','Scheduling and tasks','Reporting from the field','Data and AI tools in agriculture']),
]
def ccard(c):
    cls, lab = STATE[c['state']]
    return f'<a class="course" href="#course-{c["slug"]}" data-theme="{c["theme"]}" data-mode="{c["mode"]}" data-level="{c["level"]}" data-ord="{c["ord"]}"><span class="state {cls}">{lab}</span><h3 style="font-size:19px">{c["title"]}</h3><p>{c["sum"]}</p><span class="meta"><span>{c["mode"]}</span><span>{c["level"]}</span><span>{c["dur"]}</span><span>{c["date"]}</span><span>{c["loc"]}</span><span>{c["fee"]}</span></span><span class="link">View course</span></a>'
def opts(name, vals, label): return f'<label class="sr" style="position:absolute;left:-9999px" for="cf-{name}">{label}</label><select id="cf-{name}" name="{name}"><option value="">{label}: all</option>' + ''.join(f'<option>{v}</option>' for v in vals) + '</select>'
P.append(page('training-courses','Training Courses | Viverst Farm Training','Browse Viverst Farm training courses by theme, format and level: farm planning, crop production, records and budgeting, safe input handling, climate-smart farming and digital tools.',
 phero([('Home','#'),('Training','#training'),('Courses','')],'Training courses.','Browse by theme, format and level. Every course shows its format, duration, next date, location and fee status.','group-working-in-field','Group working together in a field','<a class="btn" href="#" data-jump="course-list">Browse courses ' + ARROW + '</a><a class="btn ghost" href="#training-calendar">Training calendar</a>') + f"""
<section class="band" style="padding-top:20px"><div class="w"><form class="filters rv" id="course-filters" onsubmit="return false">{opts("theme",sorted({c["theme"] for c in COURSES}),"Theme")}{opts("mode",sorted({c["mode"] for c in COURSES}),"Format")}{opts("level",sorted({c["level"] for c in COURSES}),"Level")}<label style="position:absolute;left:-9999px" for="cf-sort">Sort</label><select id="cf-sort" name="sort"><option value="">Sort: recommended</option><option value="ord">Next start date</option></select></form>
<div class="g3 stg" id="course-list">{"".join(ccard(c) for c in COURSES)}</div>
<div class="panel" id="course-none" hidden style="margin-top:14px"><h3>No course matches those filters yet.</h3><p class="muted" style="margin-top:8px">Clear a filter, or <a href="#training">register your interest</a> and we will tell you when one opens.</p></div></div></section>
""" + ctaband('Training for your whole team?','We design programmes around your topic, location, group size and preferred format.','woman-planting-seedling','<a class="btn" href="#training-organisations">Training for organisations ' + ARROW + '</a>'), group='training'))
for c in COURSES:
    cls, lab = STATE[c['state']]
    can = c['state'] in ('open','soon')
    act = (f'<a class="btn" href="#training-register" data-course="{c["slug"]}">{"Register" if c["state"]=="open" else "Register interest"} {ARROW}</a>' if can else
           f'<a class="btn" href="#training-organisations">Request this course {ARROW}</a>' if c['state'] in ('req','full') else
           f'<a class="btn" href="#training-courses">See open courses {ARROW}</a>')
    facts = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k,v in [('Format',c['mode']),('Level',c['level']),('Duration',c['dur']),('Next date',c['date']),('Location',c['loc']),('Fee',c['fee']),('Status',lab),('Theme',c['theme'])])
    P.append(page('course-'+c['slug'], f'{c["title"]} | Viverst Farm Training', c['sum'],
     phero([('Home','#'),('Training','#training'),('Courses','#training-courses'),(c['theme'],'')], c['title'], c['sum'], c['img'], '', act + '<a class="btn ghost" href="#" data-jump="cd-' + c['slug'] + '">Course details</a>') + f"""
<section class="band" id="cd-{c['slug']}"><div class="w g2" style="align-items:start">
<div class="rv l"><span class="state {cls}">{lab}</span><h2 style="font-size:clamp(28px,3vw,40px)">What you will be able to do</h2><div style="margin-top:22px">{ticks(c['out'])}</div>
<h3 style="margin-top:36px;margin-bottom:14px">Who it is for</h3>{ticks(c['who'])}</div>
<div class="panel rv r"><h3>Course facts</h3><dl class="facts">{facts}</dl><div class="btns" style="margin-top:22px">{act}</div></div></div></section>
<section class="band cream2"><div class="w">{head("Course outline","What the course covers")}<div class="inc stg">{''.join(f'<div><b style="font-family:var(--serif);color:var(--lime-t)">{i+1:02d}</b><h3 style="font-size:18px;margin-top:6px">{m}</h3></div>' for i,m in enumerate(c['mods']))}</div></div></section>
<section class="band"><div class="w split"><div class="panel rv l"><h3>Before you register</h3>{ticks(['No prior qualification needed unless the level says otherwise','Bring a notebook; field days need closed shoes and a hat','Online sessions need a phone or laptop with data'])}</div>
<div class="panel c rv r"><h3>Completion</h3><p class="muted">Where this course includes completion recognition, details are confirmed with the final programme.</p></div></div></section>""", group='training'))

CAL = [('Jan 2027','digital-tools-for-farms','Online'),('Mar 2027','farm-planning-essentials','Ogun State and online'),('Apr 2027','crop-production-fundamentals','Venue to be confirmed'),('May 2027','safe-input-handling','Venue to be confirmed'),('Jun 2027','climate-smart-farming','Online plus field day')]
CM = {c['slug']:c for c in COURSES}
P.append(page('training-calendar','Training Calendar | Viverst Farm Training','Upcoming Viverst Farm training sessions, with format, location and registration status.',
 phero([('Home','#'),('Training','#training'),('Calendar','')],'Training calendar.','Upcoming public sessions. Group and on-site sessions are arranged on request.','farmland-at-sunset','Farmland at sunset','<a class="btn" href="#training-courses">All courses ' + ARROW + '</a>') + f"""
<section class="band" style="padding-top:20px"><div class="w"><div class="cal stg">{''.join(f'<a href="#course-{k}"><span class="d">{m.split()[0]}<small>{m.split()[1]}</small></span><span><strong>{CM[k]["title"]}</strong><span class="muted" style="display:block;font-size:14.5px;margin-top:4px">{CM[k]["mode"]} · {l}</span></span><span class="state {STATE[CM[k]["state"]][0]}" style="margin:0">{STATE[CM[k]["state"]][1]}</span></a>' for m,k,l in CAL)}</div>
</div></section>""", group='training'))

P.append(page('training-organisations','Training for Organisations | Viverst Farm Training','Customised agricultural training for companies, cooperatives, institutions and development programmes, designed around your topic, group and location.',
 phero([('Home','#'),('Training','#training'),('For organisations','')],'Training designed around your group.','For companies, cooperatives, institutions and development programmes. We shape the topic, depth, format and location around your people.','field-team-at-work','Farm team working in the field','<a class="btn" href="#" data-jump="org-form">Request custom training ' + ARROW + '</a>') + f"""
<section class="band"><div class="w">{head("What we can deliver","Programmes that fit how your team works")}
<div class="g3 stg">{''.join(f'<div class="tile"><span class="hexi">{ic(I[i])}</span><h3 style="font-size:18px">{t}</h3><p>{d}</p></div>' for i,t,d in [("users","Staff and supervisor training","Role-specific skills, procedures, safety and record keeping."),("inst","Farmer group programmes","Cooperatives and outgrower schemes, delivered in local settings."),("field","Field demonstrations","Practical sessions on a working farm or demonstration plot."),("chart","Management training","Budgets, records, supervision and performance review."),("sun","Climate-smart practice","Water, soil cover, planting windows and risk planning."),("grad","Blended programmes","Online learning paired with field days.")])}</div></div></section>
<section class="band dark"><div class="w">{head("How it works","From your request to delivery")}<ol class="steps stg"><li><strong>Tell us the need</strong><p>Topic, participants, location, dates and format.</p></li><li><strong>Needs review</strong><p>A short call to confirm goals and participant levels.</p></li><li><strong>Programme proposal</strong><p>Outline, facilitators, schedule, materials and fees.</p></li><li><strong>Delivery and report</strong><p>Sessions delivered, attendance recorded, summary shared.</p></li></ol></div></section>
<section class="band cream2" id="org-form"><div class="w" style="max-width:900px"><div class="panel rv"><h2 style="font-size:clamp(26px,3vw,36px);margin-bottom:20px">Request custom training</h2>
<form class="form" data-form="og-done" id="og" data-subject="Custom training request"><div class="fgrid">
<div class="f"><label for="og-name">Full name</label><input id="og-name" autocomplete="name" required><span class="err">Please enter your name.</span></div>
<div class="f"><label for="og-org">Organisation</label><input id="og-org" autocomplete="organization" required><span class="err">Please enter your organisation.</span></div>
<div class="f"><label for="og-email">Email address</label><input id="og-email" type="email" autocomplete="email" required><span class="err">Please enter a valid email address.</span></div>
<div class="f"><label for="og-phone">Phone or WhatsApp</label><input id="og-phone" type="tel" autocomplete="tel" required><span class="err">Please enter a phone number we can reach.</span></div>
<div class="f"><label for="og-topic">Topic</label><select id="og-topic" required><option value="">Choose one</option>{"".join(f"<option>{t}</option>" for _,t,_ in THEMES)}<option>Something else</option></select><span class="err">Please choose a topic.</span></div>
<div class="f"><label for="og-n">Number of participants</label><input id="og-n" type="number" min="1" inputmode="numeric" required><span class="err">Please give an approximate number.</span></div>
<div class="f"><label for="og-format">Preferred format</label><select id="og-format" required><option value="">Choose one</option><option>On site at our location</option><option>Field practical</option><option>Live online</option><option>Blended</option></select><span class="err">Please choose a format.</span></div>
<div class="f"><label for="og-when">Preferred dates <small>(optional)</small></label><input id="og-when" placeholder="e.g. Q2 2027"></div>
<div class="f full"><label for="og-msg">Anything else we should know <small>(optional)</small></label><textarea id="og-msg"></textarea></div>
<label class="chk f full"><input type="checkbox" required><span>I agree to be contacted about this request, in line with the <a href="#privacy">privacy policy</a>.</span><span class="err">Please tick to continue.</span></label>
</div><button class="btn" type="submit" style="justify-self:start">Send request {ARROW}</button></form>
<div class="done" id="og-done" role="status"><h3>Nearly done. Press Send.</h3><p class="muted" style="margin-top:8px">Your reference</p><span class="ref"></span><p class="muted" style="max-width:52ch;margin:10px auto 0">Your email app has opened with your details filled in. Press Send to deliver it to {EMAIL}. If it did not open, send it another way:</p><div class="btns sendvia" style="justify-content:center;margin-top:16px"><a class="btn" data-mail href="mailto:{EMAIL}">Open email {ARROW}</a><a class="btn ghost" data-wa href="https://wa.me/2349060342734" target="_blank" rel="noopener">Send on WhatsApp</a></div><p class="muted">We will contact you to confirm the details.</p><button class="btn ghost" type="button" data-again style="margin-top:18px">Send another request</button></div></div></div></section>""", group='training'))

P.append(page('training-register','Register for Training | Viverst Farm Training','Register for a Viverst Farm training course or register your interest in an upcoming programme.',
 f"""<header class="phero" style="padding-bottom:30px"><div class="w"><nav class="crumbs ld" aria-label="Breadcrumb"><a href="#">Home</a> <span aria-hidden="true">/</span> <a href="#training">Training</a> <span aria-hidden="true">/</span> <span>Register</span></nav><h1 style="max-width:16ch"><span class="ldm"><span>Register for training.</span></span></h1><p class="lede ld" style="--i:2;margin-top:18px">Choose a course and tell us who is attending. We confirm dates, venue or link, and fees before anything is due.</p></div></header>
<section class="band" style="padding-top:20px"><div class="w" style="max-width:900px"><div class="panel rv">
<form class="form" data-form="go:training-thank-you" id="tr" data-subject="Training registration"><div class="fgrid">
<div class="f full"><label for="tr-course">Course</label><select id="tr-course" required><option value="">Choose a course</option>{"".join(f'<option value="{c["slug"]}">{c["title"]} ({STATE[c["state"]][1]})</option>' for c in COURSES if c["state"] in ("open","soon"))}</select><span class="err">Please choose a course.</span></div>
<div class="f"><label for="tr-name">Full name</label><input id="tr-name" autocomplete="name" required><span class="err">Please enter your name.</span></div>
<div class="f"><label for="tr-email">Email address</label><input id="tr-email" type="email" autocomplete="email" required><span class="err">Please enter a valid email address.</span></div>
<div class="f"><label for="tr-phone">Phone or WhatsApp</label><input id="tr-phone" type="tel" autocomplete="tel" required><span class="err">Please enter a phone number we can reach.</span></div>
<div class="f"><label for="tr-state">State</label><select id="tr-state" required><option value="">Choose a state</option>{"".join(f"<option>{x}</option>" for x in STATES)}<option>Outside Nigeria</option></select><span class="err">Please choose a state.</span></div>
<fieldset class="f full"><legend>Experience level</legend><div class="opts"><label><input type="radio" name="lvl" required> New to farming</label><label><input type="radio" name="lvl"> Some experience</label><label><input type="radio" name="lvl"> Experienced</label></div><span class="err">Please choose one.</span></fieldset>
<div class="f full"><label for="tr-org">Organisation <small>(optional)</small></label><input id="tr-org" autocomplete="organization"></div>
<label class="chk f full"><input type="checkbox" required><span>I agree to be contacted about this registration, in line with the <a href="#privacy">privacy policy</a>.</span><span class="err">Please tick to continue.</span></label>
</div><button class="btn" type="submit" style="justify-self:start">Submit registration {ARROW}</button></form></div></div></section>""", group='training'))

P.append(page('training-thank-you','Complete Your Registration | Viverst Farm Training','Send your Viverst Farm training registration to complete it.',
 f"""<header class="phero"><div class="w" style="text-align:center;max-width:820px"><span class="hexi ld" style="margin:0 auto 22px;width:72px;height:80px;background:var(--lime)">{ic(I["check"],32)}</span><h1><span class="ldm"><span>Nearly done. Press Send.</span></span></h1>
<p class="lede ld" style="--i:2;margin:18px auto 0">Your email app has opened with your registration for <strong id="ty-course">your chosen course</strong>. Press Send to deliver it to {EMAIL}.</p><div class="btns sendvia ld" style="--i:3;justify-content:center;margin-top:20px"><a class="btn" data-mail href="mailto:{EMAIL}">Open email again {ARROW}</a><a class="btn ghost" data-wa href="https://wa.me/2349060342734" target="_blank" rel="noopener">Send on WhatsApp</a></div><p class="ld" style="--i:3;margin-top:18px"><span class="muted">Your reference</span><br><span class="ref" id="ty-ref" style="display:inline-block;margin-top:8px;padding:10px 18px;border-radius:12px;background:var(--cream2);font:700 20px var(--serif)">VFT-000000</span></p></div></header>
<section class="band" style="padding-top:0"><div class="w" style="max-width:900px">{head("What happens next","Three short steps")}<ol class="tl" style="padding-left:90px">{''.join(f'<li class="rv"><span class="n">{i+1}</span><div><h3>{t}</h3><p>{d}</p></div></li>' for i,(t,d) in enumerate([("Confirmation","We confirm your place, dates, venue or online link."),("Fees and preparation","If a fee applies, we send payment details and what to bring."),("Reminder","You receive a reminder before the first session.")]))}</ol>
<div class="btns" style="margin-top:30px;justify-content:center">{btn("#training-courses","Browse more courses")}{btn("#","Back to home","ghost",arrow=False)}</div></div></section>""", group='training'))

RES = [('Farm record template','A simple daily activity, input and labour log.','Spreadsheet'),('Pre-season checklist','What to confirm before land preparation starts.','PDF checklist'),('Planting calendar guide','How to build a seasonal calendar for your crop.','PDF guide'),('Safe input handling card','A one-page reminder for farm workers.','Printable card')]
P.append(page('training-resources','Learning Resources | Viverst Farm Training','Practical learning resources from Viverst Farm Training: record templates, checklists and guides.',
 phero([('Home','#'),('Training','#training'),('Resources','')],'Learning resources.','Practical templates, checklists and guides to support what you learn in our courses.','farm-records-on-laptop','Farm records on a laptop in the field','<a class="btn" href="#training-courses">Browse courses ' + ARROW + '</a>') + f"""
<section class="band" style="padding-top:20px"><div class="w"><div class="g4 stg">{''.join(f'<div class="tile"><span class="hexi">{ic(I["crate"])}</span><span class="state soon">In preparation</span><h3 style="font-size:18px">{t}</h3><p>{d}</p><p style="margin-top:12px;font-weight:600;color:var(--ink)">{f}</p></div>' for t,d,f in RES)}</div>
</div></section>""", group='training'))

# 404
P.append(page('not-found','Page not found | Viverst Farm','This page could not be found.',
 f'''<header class="phero"><div class="w" style="text-align:center"><h1>This page could not be found.</h1><p class="lede" style="margin:18px auto 0">The link may be old or mistyped.</p><div class="btns" style="justify-content:center;margin-top:28px">{btn("#","Go to the homepage")}{btn("#services","Explore services","ghost",arrow=False)}</div></div></header>'''))

NAV = [('#','Home'),('#about','About')]
NAV2 = [('#how-we-work','How We Work'),('#projects','Projects')]
NAV3 = [('#contact','Contact')]
TR_DD = [('training','Training home','Formats, audiences and how learning works.'),('training-courses','Courses','Browse and filter the course catalogue.'),('training-calendar','Calendar','Upcoming public sessions.'),('training-organisations','For organisations','Custom programmes for groups and institutions.'),('training-resources','Resources','Templates, checklists and guides.')]
CHEV = '<svg aria-hidden="true" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M6 9l6 6 6-6"/></svg>'
dd = ''.join(f'<a href="#{k}"><b>{s["name"]}</b><span>{s["one"].split(",")[0]}.</span></a>' for k, s in SERVICES.items())
header = f'''<a class="skip" href="#" data-jump="main">Skip to content</a>
<header class="hdr"><a class="logo" href="#" aria-label="Viverst Farm home"><img src="img/viverst-farm-logo.webp" alt="Viverst Farm" width="{Image.open(IMG+"/viverst-farm-logo.webp").width}" height="120"></a>
<nav class="nav" aria-label="Main">{''.join(f'<a href="{h}">{t}</a>' for h,t in NAV)}<div class="dd" data-group="services"><button type="button" aria-expanded="false" aria-haspopup="true">Services {CHEV}</button><div class="dd-menu"><a href="#services"><b>All services</b><span>Compare and find the right route.</span></a>{dd}</div></div>{''.join(f'<a href="{h}">{t}</a>' for h,t in NAV2)}<div class="dd" data-group="training"><button type="button" aria-expanded="false" aria-haspopup="true">Training {CHEV}</button><div class="dd-menu">{''.join(f'<a href="#{h}"><b>{t}</b><span>{d}</span></a>' for h,t,d in TR_DD)}</div></div>{''.join(f'<a href="{h}">{t}</a>' for h,t in NAV3)}</nav>
<a class="btn cta" href="#request-assessment"><span class="long">Request a Farm Assessment</span><span class="short">Get assessed</span></a>
<button class="menu-btn" type="button" aria-label="Menu" aria-expanded="false" aria-controls="mnav"><svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button></header>
<nav class="mnav" id="mnav" aria-label="Mobile">{''.join(f'<a href="{h}">{t}</a>' for h,t in NAV)}<a href="#services">Services</a>{''.join(f'<a class="sub" href="#{k}">{s["name"]}</a>' for k,s in SERVICES.items())}{''.join(f'<a href="{h}">{t}</a>' for h,t in NAV2)}<a href="#training">Training</a>{''.join(f'<a class="sub" href="#{h}">{t}</a>' for h,t,d in TR_DD[1:])}{''.join(f'<a href="{h}">{t}</a>' for h,t in NAV3)}<a class="btn" href="#request-assessment">Request a Farm Assessment</a></nav>
<div class="curtain" aria-hidden="true"><svg viewBox="0 0 84 94"><polygon points="42,2 82,25 82,69 42,92 2,69 2,25" fill="none" stroke="#9abc05" stroke-width="3"/><path d="M42 70V44M42 44c0-9-6-14-15-14 0 9 6 14 15 14zM42 50c0-7 5-12 13-12 0 8-5 12-13 12" fill="none" stroke="#fefefe" stroke-width="3" stroke-linecap="round"/></svg></div>'''

footer = f'''<footer class="ftr"><div class="w"><div class="g">
<div><img src="img/viverst-farm-logo.webp" alt="Viverst Farm" width="{Image.open(IMG+"/viverst-farm-logo.webp").width}" height="120" loading="lazy"><p class="muted" style="margin-top:16px;max-width:34ch;font-size:15px">Farm setup, agricultural production and farm management for individuals, businesses and institutions.</p><p style="margin-top:12px;font-size:14.5px">Part of <a href="https://viverst.com">Viverst</a></p></div>
<div><h3>Services</h3><ul>{''.join(f'<li><a href="#{k}">{s["name"]}</a></li>' for k,s in SERVICES.items())}</ul></div>
<div><h3>Company</h3><ul><li><a href="#about">About</a></li><li><a href="#how-we-work">How we work</a></li><li><a href="#projects">Projects</a></li><li><a href="#training">Training</a></li><li><a href="#training-courses">Courses</a></li><li><a href="https://agro.viverst.com">Viverst Agro</a></li></ul></div>
<div><h3>Contact</h3><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="tel:{PHONE_T}">{PHONE}</a></li><li><a href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a></li></ul><a class="btn inkb" href="#request-assessment" style="margin-top:14px;min-height:46px;padding:12px 18px;font-size:14.5px">Request a Farm Assessment</a></div>
</div><div class="fwm rv" aria-hidden="true"><div class="fwm-t"><span class="fwm-u">Build. Produce. <em>Manage.</em><svg viewBox="0 0 24 26" aria-hidden="true"><path d="M12 1l10.4 6v12L12 25 1.6 19V7z"/></svg></span><span class="fwm-u">Build. Produce. <em>Manage.</em><svg viewBox="0 0 24 26" aria-hidden="true"><path d="M12 1l10.4 6v12L12 25 1.6 19V7z"/></svg></span><span class="fwm-u">Build. Produce. <em>Manage.</em><svg viewBox="0 0 24 26" aria-hidden="true"><path d="M12 1l10.4 6v12L12 25 1.6 19V7z"/></svg></span><span class="fwm-u">Build. Produce. <em>Manage.</em><svg viewBox="0 0 24 26" aria-hidden="true"><path d="M12 1l10.4 6v12L12 25 1.6 19V7z"/></svg></span></div></div><div class="bot"><span>© <span class="yr">2026</span> Viverst Global Limited. Lagos, Nigeria.</span><a href="#privacy">Privacy policy</a></div></div></footer>
<a class="wa" href="{WA}" target="_blank" rel="noopener" aria-label="Chat with Viverst Farm on WhatsApp"><svg aria-hidden="true" width="28" height="28" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 00-8.6 15.1L2 22l5-1.3A10 10 0 1012 2zm0 18.2c-1.6 0-3.1-.4-4.4-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1112 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 01-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 00-.7.3 3 3 0 00-.9 2.2 5.2 5.2 0 001.1 2.7 11.8 11.8 0 004.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 001.8-1.2 2.2 2.2 0 00.1-1.3c0-.2-.2-.2-.5-.4z"/></svg></a>'''

ld = {"@context":"https://schema.org","@type":"Organization","name":"Viverst Farm","url":"https://farm.viverst.com/","logo":"https://farm.viverst.com/img/viverst-farm-logo.webp","email":EMAIL,"telephone":PHONE_T,"parentOrganization":{"@type":"Organization","name":"Viverst","url":"https://viverst.com/"},"description":"Farm setup and development, agricultural production services, farm management, and advisory and training."}

# ---------- WRITE: one real HTML file per page ----------
import re
ROUTES = {'home': '/', 'about': '/about/', 'services': '/services/', 'how-we-work': '/how-we-work/', 'projects': '/projects/',
          'training': '/training/', 'training-courses': '/training/courses/', 'training-calendar': '/training/calendar/',
          'training-organisations': '/training/organisations/', 'training-register': '/training/register/',
          'training-thank-you': '/training/thank-you/', 'training-resources': '/training/resources/',
          'contact': '/contact/', 'request-assessment': '/request-assessment/', 'privacy': '/privacy/', 'not-found': '/404.html'}
for k in SERVICES: ROUTES[k] = f'/services/{k}/'
for c in COURSES: ROUTES['course-' + c['slug']] = f'/training/courses/{c["slug"]}/'

def fix_links(h):
    def a_tag(m):
        t = m.group(0)
        j = re.search(r'data-jump="([^"]+)"', t)
        if j: return re.sub(r'href="#[^"]*"', f'href="#{j.group(1)}"', t)
        hm = re.search(r'href="#([a-z0-9-]*)"', t)
        if not hm: return t
        tgt = hm.group(1) or 'home'
        if tgt not in ROUTES: return t  # an in-page anchor
        url = ROUTES[tgt]
        sv = re.search(r'data-service="([^"]+)"', t)
        cs = re.search(r'data-course="([^"]+)"', t)
        if tgt == 'request-assessment' and sv: url += f'?service={sv.group(1)}'
        if tgt == 'training-register' and cs: url += f'{cs.group(1)}/'
        return t.replace(hm.group(0), f'href="{url}"')
    h = re.sub(r'<a\b[^>]*>', a_tag, h)
    return re.sub(r'(?<=["\s,])img/', '/img/', h)

def split_h2(m):
    attrs, inner = m.group(1), m.group(2)
    if '<' in inner: return m.group(0)
    return f'<h2{attrs}>' + ' '.join(f'<span class="wd"><span style="--w:{i}">{w}</span></span>' for i, w in enumerate(inner.split(' '))) + '</h2>'

# hashed css/js so browsers never keep an old copy
FONTS = '''@font-face{font-family:Fraunces;font-style:normal;font-weight:100 900;font-display:swap;src:url(/fonts/fraunces-latin-wght-normal.woff2) format('woff2')}
@font-face{font-family:'Roboto Flex';font-style:normal;font-weight:100 1000;font-display:swap;src:url(/fonts/roboto-flex-latin-wght-normal.woff2) format('woff2')}
'''
css = FONTS + open(os.path.join(HERE, 'site.css')).read()
js = open(os.path.join(HERE, 'site.js')).read().replace('__EMAIL__', EMAIL)
for f in os.listdir(PUB):
    if re.fullmatch(r'site\.[0-9a-f]{10}\.(css|js)', f): os.remove(os.path.join(PUB, f))
CSS = f'site.{hashlib.sha1(css.encode()).hexdigest()[:10]}.css'
JS = f'site.{hashlib.sha1(js.encode()).hexdigest()[:10]}.js'
open(os.path.join(PUB, CSS), 'w').write(css)
open(os.path.join(PUB, JS), 'w').write(js)

LOGO_W = Image.open(IMG + "/viverst-farm-logo.webp").width
HDR = fix_links(header.replace(' src="img/', ' src="/img/'))
FTR = fix_links(footer)
ld = json.dumps({"@context":"https://schema.org","@type":"Organization","name":"Viverst Farm","url":SITE+"/","logo":SITE+"/img/viverst-farm-logo.webp","email":EMAIL,"telephone":PHONE_T,"parentOrganization":{"@type":"Organization","name":"Viverst","url":"https://viverst.com/"},"description":"Farm setup and development, agricultural production services, farm management, and advisory and training."})

def nav_state(h, path, group):
    def mark(m):
        t = m.group(0); hm = re.search(r'href="([^"]+)"', t)
        return t.replace('<a ', '<a aria-current="page" ', 1) if hm and hm.group(1) == path else t
    h = re.sub(r'<a\b[^>]*>', mark, h)
    if group: h = h.replace(f'<div class="dd" data-group="{group}">', f'<div class="dd cur" data-group="{group}">')
    return h

def write(path, title, desc, main, group='', home=False, noindex=False):
    url = SITE + path if path != '/404.html' else SITE + '/'
    pre = ('<link rel="preload" as="image" href="/img/agronomist-inspecting-crops-1280.webp" imagesrcset="/img/agronomist-inspecting-crops-640.webp 640w, /img/agronomist-inspecting-crops-1280.webp 1280w" imagesizes="(max-width: 900px) 90vw, 540px">' if home else '')
    doc = f'''<!DOCTYPE html>
<html lang="en-NG">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{'<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{url}">'}
<meta name="theme-color" content="#18542a">
<meta property="og:type" content="website"><meta property="og:site_name" content="Viverst Farm"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/img/og-viverst-farm-v2.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/img/favicon.png" type="image/png"><link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="preload" as="font" type="font/woff2" href="/fonts/fraunces-latin-wght-normal.woff2" crossorigin><link rel="preload" as="font" type="font/woff2" href="/fonts/roboto-flex-latin-wght-normal.woff2" crossorigin>
{pre}
<script>document.documentElement.classList.add('js');try{{if(sessionStorage.getItem('vf-curtain')){{sessionStorage.removeItem('vf-curtain');document.documentElement.classList.add('arrive')}}}}catch(e){{}}</script>
<link rel="stylesheet" href="/{CSS}">
{f'<script type="application/ld+json">{ld}</script>' if home else ''}
</head>
<body>
{nav_state(HDR, path, group)}
<div id="main" tabindex="-1">
{main}</div>
{FTR}
<script src="/{JS}" defer></script>
</body>
</html>'''
    doc = re.sub(r'<h2([^>]*)>(.*?)</h2>', split_h2, doc)
    out = os.path.join(PUB, path.strip('/'), 'index.html') if path.endswith('/') else os.path.join(PUB, path.lstrip('/'))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(doc)
    return doc

PAGE_RE = re.compile(r'<main class="page(?: on)?" id="p-([^"]+)" data-title="([^"]*)" data-desc="([^"]*)"(?: data-group="([^"]*)")?(?: hidden)?>')
sitemap, n = [], 0
for p in P:
    m = PAGE_RE.match(p); pid, title, desc, group = m.group(1), html.unescape(m.group(2)), html.unescape(m.group(3)), m.group(4) or ''
    body = fix_links(PAGE_RE.sub(f'<main class="page on" id="p-{pid}">', p, count=1))
    path = ROUTES[pid]
    write(path, title, desc, body, group, home=(pid == 'home'), noindex=pid in ('not-found', 'training-thank-you')); n += 1
    if pid not in ('not-found', 'training-thank-you'): sitemap.append(path)
    if pid == 'training-register':  # one registration page per course that is taking registrations
        for c in COURSES:
            if c['state'] not in ('open', 'soon'): continue
            b = body.replace(f'<option value="{c["slug"]}">', f'<option value="{c["slug"]}" selected>')
            write(f'/training/register/{c["slug"]}/', f'Register: {c["title"]} | Viverst Farm Training', f'Register for {c["title"]} with Viverst Farm Training.', b, group); n += 1
            sitemap.append(f'/training/register/{c["slug"]}/')

open(os.path.join(PUB, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{SITE}{u}</loc></url>\n' for u in sitemap) + '</urlset>\n')
open(os.path.join(PUB, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
print('pages written', n, '| css', CSS, '| js', JS)
