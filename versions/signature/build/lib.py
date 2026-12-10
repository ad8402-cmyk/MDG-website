"""Signature version: shared helpers, data and components for build.py."""
import html, json, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.normpath(os.path.join(ROOT, '..', '..', 'assets'))
A = '../../assets/'
SITE = 'https://www.mdgmakeuphairbrisbane.com.au/'
BIZ = SITE + '#business'
EMAIL = 'info@mdgmakeuphairbrisbane.com.au'
IG = 'https://www.instagram.com/mdg_makeup_hair'
SUBJECT = 'MDG Makeup & Hair | Booking Enquiry'
PHOTOS = json.load(open(os.path.join(ASSETS, 'data', 'photos.json')))

def esc(s): return html.escape(s, quote=True)

_size = {}
def size(path):
    if path not in _size:
        with Image.open(path) as im: _size[path] = im.size
    return _size[path]

def derive(rel, width):
    """Aspect-preserving copy of a shared image at `width` px (jpg + webp) in img/<width>/."""
    out = os.path.join(ROOT, 'img', str(width)); os.makedirs(out, exist_ok=True)
    name = os.path.splitext(os.path.basename(rel))[0]
    jpg = os.path.join(out, name + '.jpg')
    if not os.path.exists(jpg):
        im = Image.open(os.path.join(ASSETS, rel)).convert('RGB')
        if im.width > width: im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        im.save(jpg, quality=80, optimize=True, progressive=True)
        im.save(os.path.join(out, name + '.webp'), quality=76, method=5)
    return 'img/%d/%s' % (width, name), size(jpg)

def pic(rel, alt, w=None, cls='', lazy=True, sizes=None, attrs=''):
    """<picture> with webp + fallback. rel is relative to the shared assets folder.
    w: derive a local copy at that width; otherwise the shared file (and its .webp sibling) is used."""
    if w:
        base, (iw, ih) = derive(rel, w); src = base + '.jpg'; webp = base + '.webp'
    else:
        iw, ih = size(os.path.join(ASSETS, rel)); src = A + rel
        webp = A + os.path.splitext(rel)[0] + '.webp'
        if not os.path.exists(os.path.join(ASSETS, os.path.splitext(rel)[0] + '.webp')): webp = None
    load = 'loading="lazy" decoding="async"' if lazy else 'fetchpriority="high" decoding="async"'
    s = ' sizes="%s"' % sizes if sizes else ''
    source = '<source type="image/webp" srcset="%s">' % webp if webp else ''
    return '<picture%s>%s<img src="%s" alt="%s" width="%d" height="%d" %s%s%s></picture>' % (
        ' class="%s"' % cls if cls else '', source, src, esc(alt), iw, ih, load, s, (' ' + attrs) if attrs else '')

def gp(i, w=900, cls='', lazy=True, alt=None):
    p = PHOTOS[i]; return pic(p['file'], p['alt'] if alt is None else alt, w=w, cls=cls, lazy=lazy)

def thumb(i, alt=None, cls=''):
    p = PHOTOS[i]; return pic(p['thumb'], p['alt'] if alt is None else alt, cls=cls)

# ---------- icons (simple line set, drawn for this build) ----------
_I = {
 'ring': '<circle cx="12" cy="15" r="6"/><path d="M9 5h6l-3 4z"/>',
 'party': '<circle cx="8" cy="8" r="3"/><circle cx="16.5" cy="9" r="2.5"/><path d="M2.5 20c0-3.5 2.5-6 5.5-6s5.5 2.5 5.5 6M14.5 14.3c.6-.2 1.3-.3 2-.3 2.8 0 5 2.2 5 5.5"/>',
 'sparkle': '<path d="M12 3c.6 4.8 2.2 6.4 7 7-4.8.6-6.4 2.2-7 7-.6-4.8-2.2-6.4-7-7 4.8-.6 6.4-2.2 7-7z"/><path d="M19 16.5c.2 1.7.8 2.3 2.5 2.5-1.7.2-2.3.8-2.5 2.5-.2-1.7-.8-2.3-2.5-2.5 1.7-.2 2.3-.8 2.5-2.5z"/>',
 'camera': '<path d="M3 8.5A1.5 1.5 0 0 1 4.5 7H7l1.5-2.5h7L17 7h2.5A1.5 1.5 0 0 1 21 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5z"/><circle cx="12" cy="12.8" r="3.6"/>',
 'mail': '<rect x="3" y="5.5" width="18" height="13" rx="1.5"/><path d="M3.5 7l8.5 6.5L20.5 7"/>',
 'brush': '<path d="M14 4l6 6-8.5 8.5a3 3 0 0 1-2 .9L5 20l.6-4.5a3 3 0 0 1 .9-2z"/><path d="M12 6l6 6"/>',
 'calendar': '<rect x="3.5" y="5" width="17" height="15" rx="1.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/><path d="M9 15l2 2 4-4"/>',
 'card': '<rect x="3" y="6" width="18" height="12.5" rx="1.5"/><path d="M3 10.5h18M6.5 15h4"/>',
 'pin': '<path d="M12 21s-6.5-6.2-6.5-11a6.5 6.5 0 0 1 13 0c0 4.8-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.4"/>',
 'heart': '<path d="M12 20s-7.5-4.6-7.5-10.2A4.3 4.3 0 0 1 12 7.4a4.3 4.3 0 0 1 7.5 2.4C19.5 15.4 12 20 12 20z"/>',
 'eye': '<path d="M2.5 12.5C5 8.5 8.3 6.5 12 6.5s7 2 9.5 6c-2.5 4-5.8 6-9.5 6s-7-2-9.5-6z"/><circle cx="12" cy="12.5" r="2.8"/><path d="M5 6.5L3.8 4.8M9 4.8l-.5-2M15 4.8l.5-2M19 6.5l1.2-1.7"/>',
 'comb': '<path d="M4 5h16v5H4zM6 10v9M9 10v9M12 10v9M15 10v9M18 10v9"/>',
 'clock': '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5.3l3.3 2"/>',
 'kit': '<rect x="3" y="8" width="18" height="11.5" rx="1.5"/><path d="M8.5 8V6a1.5 1.5 0 0 1 1.5-1.5h4A1.5 1.5 0 0 1 15.5 6v2M3 13h18M10.5 13v2h3v-2"/>',
 'leaf': '<path d="M5 19c0-8 5-13 14-14 0 9-5 14-13 14"/><path d="M5 19c2.5-4.5 5.5-7.5 9.5-9.5"/>',
 'check': '<path d="M4.5 12.5l5 5 10-11"/>',
 'star': '<path d="M12 3.5l2.5 5.4 5.9.7-4.4 4 1.2 5.8L12 16.5l-5.2 2.9L8 13.6l-4.4-4 5.9-.7z"/>',
 'phone': '<path d="M6.5 3.5h3l1.5 4.5-2 1.3a11 11 0 0 0 5.2 5.2l1.3-2 4.5 1.5v3A2 2 0 0 1 18 19.5C10.3 19.5 4.5 13.7 4.5 6a2 2 0 0 1 2-2.5z"/>',
 'insta': '<rect x="4" y="4" width="16" height="16" rx="4.5"/><circle cx="12" cy="12" r="3.6"/><circle cx="16.7" cy="7.3" r=".6"/>',
 'arrow': '<path d="M4 12h15M13.5 6.5L19 12l-5.5 5.5"/>',
 'chev': '<path d="M6 9l6 6 6-6"/>',
 'plus': '<path d="M12 5v14M5 12h14"/>',
 'lips': '<path d="M3 12c3-1 5-4 7-4 1 0 1.5.7 2 .7s1-.7 2-.7c2 0 4 3 7 4-3 3.5-6 5-9 5s-6-1.5-9-5z"/><path d="M3 12c3 .8 6 1 9 1s6-.2 9-1"/>',
 'car': '<path d="M4 16.5v-4l2-5.5h12l2 5.5v4M3 16.5h18M6.5 16.5v2M17.5 16.5v2M4.5 12.5h15"/><circle cx="7.5" cy="14.5" r=".7"/><circle cx="16.5" cy="14.5" r=".7"/>',
 'doc': '<path d="M6.5 3.5h8l3.5 3.5v13.5h-11.5z"/><path d="M14.5 3.5V7H18M9 11.5h6M9 14.5h6M9 17.5h4"/>',
}
def icon(name, cls='ico'):
    return '<svg class="%s" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">%s</svg>' % (cls, _I[name])

# ---------- small pieces ----------
def pill(label, href, kind='', extra=''):
    return '<a class="pill%s" href="%s"%s><span>%s</span>%s</a>' % (' pill--' + kind if kind else '', href, (' ' + extra) if extra else '', label, icon('arrow', 'pill__arr'))

def eyebrow(t, tag='p'): return '<%s class="eyebrow" data-reveal="fade">%s</%s>' % (tag, t, tag)
def S(t): return '<span class="script">%s</span>' % t
def divider(): return '<div class="divider" data-reveal="fade" aria-hidden="true"><span></span>%s<span></span></div>' % icon('sparkle', 'divider__ico')

def ticker(inner=None, cls='', speed=70):
    inner = inner or 'Ways to work %s us' % S('with')
    item = '<span class="ticker__item">%s</span><span class="ticker__slash" aria-hidden="true">/</span>' % inner
    return ('<div class="mq ticker %s" data-marquee data-speed="%d"><div class="mq__track"><div class="mq__group">%s</div></div></div>'
            % (cls, speed, item * 4))

def checklist(items, cls=''):
    return '<ul class="checks %s" data-reveal-stagger="0.07">%s</ul>' % (cls, ''.join('<li data-reveal="up">%s<span>%s</span></li>' % (icon('check', 'checks__ico'), i) for i in items))

def iconboxes(items, cls=''):
    return '<ul class="iboxes %s" data-reveal-stagger="0.1">%s</ul>' % (cls, ''.join(
        '<li class="ibox" data-reveal="up">%s<p>%s</p></li>' % (icon(i, 'ibox__ico'), t) for i, t in items))

def counters():
    rows = [(26, 'years in makeup &amp; hair'), (4, 'artists in the team'), (12, 'luxury kit brands')]
    return '<dl class="counters" data-reveal-stagger="0.15">%s</dl>' % ''.join(
        '<div class="counter" data-reveal="up"><dd><span data-count-to="%d">%d</span></dd><dt>%s</dt></div>' % (n, n, l) for n, l in rows)

WAYS = [
 dict(key='bridal', title='The Bridal Package', href='bridal', img=PHOTOS[55]['file'],
      alt=PHOTOS[55]['alt'],
      line='Wedding-day makeup and hair for brides, bridal parties and mothers. We come to you.',
      price='Bride $395 &middot; Bridal party $275 pp', short='Brides, bridal parties and mothers'),
 dict(key='formals', title='Formals &amp; Events', href='formals-events', img='img/service-formals.jpg',
      alt='Soft glam formal makeup with a glossy pink lip and soft waves on a smiling client',
      line='Polished, long-lasting looks for formals, galas, corporate events and special occasions.',
      price='Makeup $170 &middot; Hair &amp; makeup from $340', short='Formals, galas, corporate and birthdays'),
 dict(key='editorial', title='Editorial &amp; Photography', href='our-services#editorial', img='img/service-editorial.jpg',
      alt='Editorial look with a bold red lip and a red printed dress among tropical leaves',
      line='Fashion editorials, campaigns, test shoots and branding shoots, with photography by Marike.',
      price='Quoted individually', short='Editorials, campaigns and branding shoots'),
]

def flipcards():
    out = []
    for w in WAYS:
        out.append('''<article class="flip way" data-reveal="up">
  <div class="flip__inner">
    <div class="flip__front way__front">%s<div class="way__label"><h3 class="way__title">%s</h3><button type="button" class="flip__toggle way__more" aria-expanded="false" aria-label="Show details: %s">%s</button></div></div>
    <div class="flip__back way__back"><p class="way__kicker">%s</p><p class="way__line">%s</p><p class="way__price">%s</p><a class="pill pill--light" href="%s"><span>Learn more<span class="vh"> about %s</span></span>%s</a></div>
  </div>
</article>''' % (pic(w['img'], w['alt'], w=800), w['title'], w['title'], icon('plus', 'way__plus'), w['title'], w['line'], w['price'], w['href'], w['title'], icon('arrow', 'pill__arr')))
    return '<div class="ways" data-reveal-stagger="0.14">%s</div>' % ''.join(out)

def ways_band(extra_cls=''):
    return '''<section class="sec sec--dark waysband %s" aria-labelledby="ways-h">
  <h2 id="ways-h" class="vh">Ways to work with us</h2>
  <div aria-hidden="true">%s</div>
  <div class="wrap">%s</div>
</section>''' % (extra_cls, ticker(), flipcards())

TESTI = [
 dict(name='Sarah', head='Lasted all day and night', img='img/testimonial-sarah.jpg',
      q='MDG Makeup and Hair exceeded my expectations! They created a stunning look that lasted all day and night. Highly recommended.'),
 dict(name='Emily', head='Like a princess', img='img/testimonial-emily.jpg',
      q='The team at MDG Makeup and Hair made me feel like a princess on my wedding day. Their attention to detail and professionalism were exceptional.'),
 dict(name='Jessica', head='Beautiful and confident', img='img/testimonial-jessica.jpg',
      q="I couldn't have been happier with the results. MDG Makeup and Hair truly made me feel beautiful and confident for my special event."),
 dict(name='Olivia', head='Brought my ideas to life', img='img/testimonial-olivia.jpg',
      q='I was amazed by the talent and creativity of the team. They listened to my ideas and brought them to life, making me feel incredible.'),
]
def T(name): return next(t for t in TESTI if t['name'] == name)

def carousel(slides, label, cls=''):
    return '''<div class="car %s" data-carousel>
  <div class="car__track" tabindex="0" role="group" aria-roledescription="carousel" aria-label="%s">%s</div>
  <div class="car__ui"><button type="button" class="car__btn" data-car-prev aria-label="Previous">%s</button><div class="car__dots" data-car-dots></div><button type="button" class="car__btn" data-car-next aria-label="Next">%s</button></div>
</div>''' % (cls, label, ''.join(slides), icon('arrow', 'car__arr car__arr--prev'), icon('arrow', 'car__arr'))

def testi_slides(hl='h3'):
    return ['''<figure class="car__slide tcard">
  <%s class="tcard__head">%s</%s>
  <blockquote class="tcard__q"><p>&ldquo;%s&rdquo;</p></blockquote>
  <figcaption class="tcard__who">%s<span>%s</span></figcaption>
</figure>''' % (hl, t['head'], hl, esc(t['q']), pic(t['img'], '%s, an MDG client' % t['name'], w=200), t['name']) for t in TESTI]

def testimonials(heading='What our clients say&hellip;', btn=True, cls='', tag='h2'):
    return '''<section class="sec testi %s" aria-labelledby="testi-h">
  <div class="wrap">
    <div class="testi__top"><%s id="testi-h" class="h-lg" data-reveal="up">%s</%s>%s</div>
    %s
    %s
  </div>
</section>''' % (cls, tag, heading, tag, ('<div data-reveal="fade">%s</div>' % pill('See our work', 'make-up-hair')) if btn else '', divider(), carousel(testi_slides(), 'Client testimonials', 'car--testi'))

FAQ = [
 ('Do you come to me?', 'Yes: we are a mobile team based in Albany Creek and travel across Brisbane and beyond. Travel starts from $55, is quoted by location, and parking and tolls are additional.'),
 ('How much is bridal hair and makeup in Brisbane?', 'Bride hair & makeup is $395; bridal party hair & makeup is $275 per person; mother of the bride/groom hair & makeup is $260.'),
 ('Do you offer bridal trials?', 'Yes: a bridal hair & makeup trial is $300, held on weekdays in Albany Creek. Mobile trials are available with travel added.'),
 ('Can I book only hair or only makeup for my wedding day?', "Hair-only and makeup-only wedding-day services must form part of a group booking; single-service bookings aren't available."),
 ('How do I secure my wedding date?', 'A 50% deposit secures your booking, and the wedding balance is due one week before.'),
 ('Is there a charge for early starts or public holidays?', 'Starts before 6:00 am are +$100 per artist; public holidays are +15%.'),
 ('Do you work with hair extensions?', 'Yes: we specialise in extensions, padding and fine hair. Clip-in extension placement is +$30 for formals and events, and +$35 per person for the bridal party.'),
 ("What's included in a formal or event appointment?", 'Luxury skin prep, long-wearing makeup and custom lashes, personalised hair styling with face-framing trimming if needed, and a touch-up kit.'),
 ('Do you also offer photography?', 'Yes: Marike photographs branding and content shoots, milestone birthdays, formals, family and small weddings, and can combine the shoot with makeup and hair.'),
]
def faq_ld(idx):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": FAQ[i][0], "acceptedAnswer": {"@type": "Answer", "text": FAQ[i][1]}} for i in idx]}

def accordion(items, cls='', name=None):
    """items: (summary_html, body_html). Native <details>, so it works without JavaScript."""
    return '<div class="acc %s">%s</div>' % (cls, ''.join(
        '<details class="acc__item"%s><summary><span>%s</span>%s</summary><div class="acc__body">%s</div></details>' % (
            ' name="%s"' % name if name else '', s, icon('plus', 'acc__plus'), b) for s, b in items))

def faq_section(idx, title='Frequently asked questions', cls=''):
    return '''<section class="sec faq %s" id="faq" aria-labelledby="faq-h">
  <div class="wrap wrap--narrow">
    %s
    <h2 id="faq-h" class="h-lg" data-reveal="up">%s</h2>
    <div data-reveal="up">%s</div>
  </div>
</section>''' % (cls, eyebrow('Good to know'), title, accordion([(esc(FAQ[i][0]), '<p>%s</p>' % esc(FAQ[i][1])) for i in idx], 'acc--faq'))

def price_table(caption, rows, note=''):
    body = ''.join('<tr><th scope="row">%s</th><td>%s</td></tr>' % r for r in rows)
    return '<div class="ptable" data-reveal="up"><table><caption>%s</caption><thead class="vh"><tr><th scope="col">Service</th><th scope="col">Price</th></tr></thead><tbody>%s</tbody></table>%s</div>' % (caption, body, note)

BRIDAL_ROWS = [('Bride &middot; hair &amp; makeup', '$395'), ('Bridal party &middot; hair &amp; makeup', '$275 per person'), ('Mother &middot; hair &amp; makeup', '$260'),
               ('Bride &middot; makeup only', '$200'), ('Bride &middot; hair only', '$200'), ('Bridal hair &amp; makeup trial', '$300')]
BRIDAL_EXTRA_ROWS = [('Extra-long / very thick bridal hair', '+$35'), ('Bridal party clip-in placement', '+$35 per person'), ('Flower girl', '$95')]
FORMAL_ROWS = [('Makeup', '$170'), ('Hairstyling', 'from $170'), ('Hair &amp; makeup', 'from $340'), ('Extra-long / very thick hair', '+$30'), ('Clip-in extension placement', '+$30')]
TRAVEL_ROWS = [('Mobile travel <small>Quoted by location; parking and tolls additional</small>', 'from $55'), ('Early starts before 6:00 am', '+$100 per artist'), ('Public holidays', '+15%'),
               ('Deposit to secure your booking', '50%'), ('Wedding balance', 'due one week prior')]
MIN_NOTE = '<p class="ptable__note"><strong>Minimum booking required:</strong> hair-only and makeup-only wedding-day services must form part of a group booking (no single-service bookings).</p>'
BRIDAL_INCL = ['Luxury skin prep', 'Premium lashes', 'Hair padding', 'Veil &amp; clip-in placement', 'Body glow', 'Touch-up kit']

def cta_band(h, line, label, href, img=None, cls=''):
    return '''<section class="sec cta %s" aria-labelledby="cta-h">
  <div class="wrap cta__in">
    %s
    <div class="cta__txt">
      <h2 id="cta-h" class="h-xl" data-reveal="up">%s</h2>
      <p class="lede" data-reveal="up" data-reveal-delay="100">%s</p>
      <div data-reveal="up" data-reveal-delay="200">%s</div>
    </div>
  </div>
</section>''' % (cls, ('<div class="cta__img arch" data-reveal="zoom"><div data-parallax="0.04">%s</div></div>' % img) if img else '', h, line, pill(label, href))

# ---------- forms ----------
def field(name, label, typ='text', req=False, ac='', cls='', ph=''):
    r = ' required aria-required="true"' if req else ''
    star = ' <span aria-hidden="true">*</span>' if req else ''
    a = ' autocomplete="%s"' % ac if ac else ''
    if typ == 'textarea':
        ctl = '<textarea id="f-%s" name="%s" rows="5"%s placeholder="%s"></textarea>' % (name, label, r, ph)
    else:
        ctl = '<input id="f-%s" name="%s" type="%s"%s%s>' % (name, label, typ, r, a)
    return '<p class="field %s"><label for="f-%s">%s%s</label>%s</p>' % (cls, name, label, star, ctl)

def form(kind='full'):
    f = [field('first', 'First name', req=(kind == 'full'), ac='given-name', cls='field--half'),
         field('last', 'Last name', req=(kind == 'full'), ac='family-name', cls='field--half'),
         field('email', 'Email', 'email', req=True, ac='email', cls='field--half')]
    if kind == 'full':
        f += [field('phone', 'Phone', 'tel', ac='tel', cls='field--half'),
              field('date', 'Event date', 'date', cls='field--half'),
              field('where', 'Where will we be doing your service(s)?', cls='field--half'),
              '<fieldset class="field checks-field"><legend>What services are you interested in?</legend>%s</fieldset>' % ''.join(
                  '<label class="chk"><input type="checkbox" name="Services" value="%s"><span>%s</span></label>' % (v, v) for v in ['Consultation', 'Trial Session', 'Hairstyling', 'Makeup']),
              field('msg', 'Anything else you would like to share or ask?', 'textarea', ph='Leave us a message...')]
    else:
        f += ['<p class="field field--half"><label for="f-svc">Service</label><select id="f-svc" name="Service"><option value="">Please choose</option>%s</select></p>' % ''.join(
                  '<option>%s</option>' % o for o in ['Bridal makeup &amp; hair', 'Formals &amp; events', 'Editorial makeup &amp; hair', 'Hairstyling', 'Photography']),
              field('msg', 'Message', 'textarea', ph='Tell us your date, location and what you have in mind...')]
    # FORM SERVICE: to send enquiries without the visitor's email app, replace the mailto action below with a
    # form-service endpoint (e.g. https://formspree.io/f/XXXXXXXX), keep method="post" and remove data-mailto.
    return '''<!-- FORM SERVICE: swap the mailto action for a form-service endpoint (e.g. Formspree) and remove data-mailto -->
<form class="form" action="mailto:%s?subject=%s" method="post" enctype="text/plain" data-mailto="%s" data-subject="%s" novalidate>
  <div class="form__grid">%s</div>
  <p class="form__err" role="alert" hidden></p>
  <div class="form__foot"><button class="pill" type="submit"><span>%s</span>%s</button><p class="form__note">Sending opens your own email app with your details filled in. Nothing is stored on this website.</p></div>
  <p class="form__ok" role="status" hidden>Thank you. Your email app should now be open with your enquiry ready to send. If it didn't open, email us at <a href="mailto:%s">%s</a> or call <a href="tel:+61410616408">0410 616 408</a>.</p>
</form>''' % (EMAIL, esc(SUBJECT).replace(' ', '%20').replace('|', '%7C').replace('&amp;', '%26'), EMAIL, esc(SUBJECT), ''.join(f), 'Send enquiry' if kind == 'full' else 'Get a quote', icon('arrow', 'pill__arr'), EMAIL, EMAIL)

def nap(cls=''):
    return '''<address class="nap %s">
  <p><span class="nap__l">Call</span><a href="tel:+61410616408">0410 616 408</a></p>
  <p><span class="nap__l">Email</span><a href="mailto:%s">%s</a></p>
  <p><span class="nap__l">Based in</span>Albany Creek, Brisbane, QLD 4035<br>Mobile across Brisbane &amp; beyond</p>
  <p><span class="nap__l">Instagram</span><a href="%s" rel="noopener">@mdg_makeup_hair</a></p>
</address>''' % (cls, EMAIL, EMAIL, IG)
