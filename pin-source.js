// Forward only the public numeric Pin ID. Keep existing campaign identifiers.
(() => {
  const pin = new URLSearchParams(location.search).get('pin');
  if (!pin || !/^[0-9]{1,12}$/.test(pin)) return;
  for (const anchor of document.querySelectorAll('a[href]')) {
    const url = new URL(anchor.href, location.href);
    if (url.origin !== 'https://www.etsy.com' || !url.pathname.startsWith('/listing/')) continue;
    url.searchParams.set('utm_content', 'pin_' + pin);
    anchor.href = url.href;
  }
})();
