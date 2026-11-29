/* Compatibility route only; never an additional product page. No external destination. */
(() => {
  const es = document.documentElement.lang === 'es';
  const reference = es ? '/es/referencia/' : '/reference/';
  const start = es ? '/es/empezar/' : '/start/';
  const destinations = {
    intro: reference + '#responsibilities', trust: reference + '#responsibilities',
    evidence: start + '#first-task', limits: start + '#adoption-limits',
    continue: start + '#handoff'
  };
  const key = location.hash.slice(1);
  location.replace(Object.hasOwn(destinations, key) ? destinations[key] : reference + '#responsibilities');
})();
