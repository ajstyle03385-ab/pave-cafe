/* Pavé Cafe — motion and forms. No libraries: transforms only, one animation frame per scroll, nothing runs
   while it is off screen, and people who ask their device for less motion get a still page. */
;(() => {
  const config = window.PAVE_CONFIG || {}
  const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  const $ = (selector, root = document) => root.querySelector(selector)
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)]

  /* ---------- nav, drawer, badge ---------- */
  const nav = $('.nav')
  const badge = $('.badge')
  const hero = $('.hero')
  const toggle = $('.menu-toggle')
  const drawer = $('.drawer')
  if (toggle && drawer) {
    const set = open => {
      drawer.classList.toggle('open', open)
      toggle.setAttribute('aria-expanded', String(open))
      document.body.style.overflow = open ? 'hidden' : ''
    }
    toggle.addEventListener('click', () => set(!drawer.classList.contains('open')))
    $$('a', drawer).forEach(a => a.addEventListener('click', () => set(false)))
  }
  if (badge) {
    const forms = $$('#reserve, #member')
    const seen = new Set()
    const io = new IntersectionObserver(entries => {
      entries.forEach(e => (e.isIntersecting ? seen.add(e.target) : seen.delete(e.target)))
      badge.classList.toggle('hide', seen.size > 0)
    }, { threshold: 0.2 })
    forms.forEach(f => io.observe(f))
  }

  /* ---------- reveal on scroll ---------- */
  const reveal = $$('.rv, .rv-img')
  if (still || !('IntersectionObserver' in window)) reveal.forEach(el => el.classList.add('in'))
  else {
    const io = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (e.isIntersecting) {
          e.target.classList.add('in')
          io.unobserve(e.target)
        }
      })
    }, { rootMargin: '0px 0px -10% 0px', threshold: 0.08 })
    reveal.forEach(el => io.observe(el))
  }

  /* ---------- parallax ---------- */
  // data-speed: how far a layer drifts against the scroll (0.1 gentle … 0.4 strong). Only layers in view move.
  const layers = $$('[data-speed]').map(el => ({ el, speed: parseFloat(el.dataset.speed) || 0.15, box: el.parentElement, on: false }))
  const heroBg = hero && $('.bg', hero)
  const heroCenter = hero && $('.center', hero)
  let ticking = false
  let viewH = window.innerHeight

  if (!still && layers.length && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(entries => {
      entries.forEach(e => {
        const layer = layers.find(l => l.box === e.target)
        if (layer) layer.on = e.isIntersecting
      })
    }, { rootMargin: '200px 0px' })
    layers.forEach(l => io.observe(l.box))
  }

  function frame() {
    ticking = false
    const y = window.scrollY
    if (nav && hero) nav.classList.toggle('scrolled', y > 40)
    if (still) return
    if (heroBg && y < viewH * 1.2) {
      heroBg.style.transform = `translate3d(0, ${y * 0.35}px, 0)`
      if (heroCenter) {
        heroCenter.style.transform = `translate3d(0, ${y * 0.18}px, 0)`
        heroCenter.style.opacity = String(Math.max(0, 1 - y / (viewH * 0.75)))
      }
    }
    // Read every position first, then write: no forced layout between layers.
    const moves = []
    for (const l of layers) {
      if (!l.on) continue
      const r = l.box.getBoundingClientRect()
      moves.push([l.el, (r.top + r.height / 2 - viewH / 2) * -l.speed])
    }
    for (const [el, shift] of moves) el.style.transform = `translate3d(0, ${shift.toFixed(1)}px, 0)`
  }
  const request = () => {
    if (!ticking) {
      ticking = true
      requestAnimationFrame(frame)
    }
  }
  window.addEventListener('scroll', request, { passive: true })
  window.addEventListener('resize', () => {
    viewH = window.innerHeight
    request()
  }, { passive: true })
  request()

  /* ---------- menu page: highlight the tab of the section in view ---------- */
  const tabs = $$('.tabs a')
  if (tabs.length && 'IntersectionObserver' in window) {
    const strip = $('.tabs')
    const io = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (!e.isIntersecting) return
        tabs.forEach(t => {
          const on = t.getAttribute('href') === '#' + e.target.id
          t.classList.toggle('on', on)
          if (on) strip.scrollTo({ left: t.offsetLeft - strip.clientWidth / 2 + t.clientWidth / 2, behavior: still ? 'auto' : 'smooth' })
        })
      })
    }, { rootMargin: '-45% 0px -50% 0px' })
    $$('.mcat').forEach(s => io.observe(s))
  }

  /* ---------- forms ---------- */
  const branches = Array.isArray(config.branches) ? config.branches : []
  const phoneText = config.phone || 'the restaurant'
  const pad = n => String(n).padStart(2, '0')
  const dayKey = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`

  $$('[data-branch-field]').forEach(box => {
    if (branches.length > 1) {
      const select = document.createElement('select')
      select.name = 'branch'
      select.required = true
      select.id = box.dataset.branchField
      select.innerHTML = '<option value="">Choose…</option>' + branches.map(b => `<option value="${b.id}">${b.name}</option>`).join('')
      box.append(select)
    } else {
      const input = document.createElement('input')
      input.type = 'hidden'
      input.name = 'branch'
      input.value = branches[0]?.id || ''
      const shown = document.createElement('span')
      shown.className = 'fixed'
      shown.textContent = branches[0]?.name || 'Pavé Cafe'
      box.append(input, shown)
      box.querySelector('label')?.removeAttribute('for')
    }
  })

  const date = $('#r-date')
  if (date) {
    const today = new Date()
    const last = new Date()
    last.setMonth(last.getMonth() + 6)
    date.min = dayKey(today)
    date.max = dayKey(last)
    date.value = dayKey(today)
  }
  const time = $('#r-time')
  if (time) {
    // Open 12 pm – 1 am: bookings every half hour from 12:00 to 00:00.
    const slots = []
    for (let m = 12 * 60; m <= 24 * 60; m += 30) slots.push(`${pad(Math.floor(m / 60) % 24)}:${pad(m % 60)}`)
    const label = s => {
      const h = Number(s.slice(0, 2))
      return `${h % 12 || 12}:${s.slice(3)} ${h < 12 ? 'am' : 'pm'}`
    }
    time.innerHTML = slots.map(s => `<option value="${s}"${s === '20:00' ? ' selected' : ''}>${label(s)}</option>`).join('')
  }
  const birthday = $('#m-birthday')
  if (birthday) birthday.max = dayKey(new Date())

  const names = { name: 'your name', phone: 'the phone number', date: 'the date', time: 'the time', guests: 'the number of guests', note: 'the note', branch: 'the restaurant', birthday: 'your birthday', favourite: 'the favourite dish / address', offers: 'the offers box' }

  function show(box, kind, title, text) {
    box.className = `msg ${kind} show`
    box.innerHTML = ''
    const b = document.createElement('b')
    b.textContent = title
    box.append(b, document.createTextNode(text))
    box.scrollIntoView({ block: 'nearest', behavior: still ? 'auto' : 'smooth' })
  }

  function wire(form, path, collect, done) {
    if (!form) return
    const box = $('.msg', form)
    const button = $('button[type=submit]', form)
    form.addEventListener('input', e => e.target.closest('.f')?.classList.remove('bad'))
    form.addEventListener('submit', async e => {
      e.preventDefault()
      $$('.f.bad', form).forEach(f => f.classList.remove('bad'))
      if (!form.reportValidity()) return
      // A field only robots fill in: pretend it worked and send nothing.
      if ($('.hp input', form)?.value) {
        done(form, box)
        return
      }
      button.disabled = true
      const label = button.textContent
      button.textContent = 'Sending…'
      try {
        const response = await fetch(config.apiBase.replace(/\/$/, '') + path, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(collect(new FormData(form))),
        })
        const answer = await response.json().catch(() => ({}))
        if (response.ok && answer.status === 'received') done(form, box)
        else if (answer.status === 'already-registered')
          show(box, 'info', 'You are already a member.', ' This phone number is already registered with us. Just give your number at the counter to collect your points.')
        else if (response.status === 400 && answer.status === 'invalid') {
          const field = answer.field && form.elements[answer.field]
          const cell = field && (field.closest ? field.closest('.f') : null)
          if (cell) cell.classList.add('bad')
          show(box, 'err', 'Please check the form.', answer.field ? ` Something is not right with ${names[answer.field] || answer.field}.` : ' Some details could not be read.')
        } else if (response.status === 429)
          show(box, 'err', 'Too many tries.', ` Please wait a little, or call us on ${phoneText}.`)
        else show(box, 'err', 'Could not send.', ` Please call us on ${phoneText} and we will take it by phone.`)
      } catch {
        show(box, 'err', 'Could not send.', ` Please check your connection, or call us on ${phoneText}.`)
      } finally {
        button.disabled = false
        button.textContent = label
      }
    })
  }

  wire(
    $('#reserve-form'),
    '/api/public/reservations',
    data => {
      const body = {
        branch: data.get('branch'),
        name: String(data.get('name') || '').trim(),
        phone: String(data.get('phone') || '').trim(),
        date: data.get('date'),
        time: data.get('time'),
        guests: Number(data.get('guests')),
      }
      const note = String(data.get('note') || '').trim()
      if (note) body.note = note
      return body
    },
    (form, box) => {
      const data = new FormData(form)
      const g = Number(data.get('guests'))
      const when = new Date(data.get('date') + 'T12:00:00').toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'long' })
      show(box, 'ok', 'Request sent, thank you!', ` We have your request for ${g} ${g === 1 ? 'guest' : 'guests'} on ${when}. It is a request until our team confirms it: we will call or WhatsApp you on ${data.get('phone')} shortly.`)
      form.reset()
      if (date) date.value = dayKey(new Date())
    }
  )

  wire(
    $('#member-form'),
    '/api/public/members',
    data => {
      const body = {
        branch: data.get('branch'),
        name: String(data.get('name') || '').trim(),
        phone: String(data.get('phone') || '').trim(),
        birthday: data.get('birthday'),
        offers: data.get('offers') === 'yes',
      }
      const favourite = String(data.get('favourite') || '').trim()
      if (favourite) body.favourite = favourite
      return body
    },
    (form, box) => {
      show(box, 'ok', 'Welcome to Pavé!', ' You are now a member. Give your phone number at the counter on your next visit to collect your points.')
      form.reset()
    }
  )
})()
