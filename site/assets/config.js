/*
 * Website settings: the one place to change when the software moves.
 *
 * apiBase   The restaurant software's public address (no slash at the end), e.g. https://app.pavecafe.pk
 *           The software must list this website's address in its WEBSITE_ORIGINS setting.
 * branches  The restaurant(s) a guest can book at: id = the branch id in the software (Admin → Branches),
 *           name = what guests see. With one branch the form shows it without a choice.
 * phone     Shown when a form can not be sent, so the guest can call instead.
 */
window.PAVE_CONFIG = {
  apiBase: 'http://127.0.0.1:3001',
  branches: [{ id: 'pave-cafe', name: 'Pavé Cafe' }],
  phone: '+92 3XX XXXXXXX',
}
