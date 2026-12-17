/* Translate only visible catalogue cards; never block initial HTML or request the whole DB. */
(() => {
  const elements=[...document.querySelectorAll('[data-localization-url]')];
  if (!elements.length) return;
  const waiting=[];const pending=new Map();const completed=new Map();
  let active=0, stopped=false;
  function apply(element,data) {
    for(const node of element.querySelectorAll('[data-localized-title]')) {
      if(data.title) node.textContent=data.title;
    }
    for(const node of element.querySelectorAll('[data-localized-description]')) {
      if(!element.dataset.manual && data.description) node.textContent=data.description;
    }
    for(const node of element.querySelectorAll('[data-localized-alt]')) {
      if(data.title) node.alt=data.title;
    }
  }
  function pump() {
    if(stopped) return;
    while(active<3 && waiting.length) {
      const url=waiting.shift();
      active++;
      fetch(url,{credentials:'same-origin',cache:'no-store'})
        .then(r=>{if(!r.ok)throw Error('unavailable');return r.json();})
        .then(data=>{
          (pending.get(url)||[]).forEach(el=>apply(el,data));
          if(data.complete) completed.set(url,data);
          
        })
        .catch(()=>{})
        .finally(()=>{pending.delete(url);active--;pump();});
    }
  }
  function enqueue(element) {
    const url=element.dataset.localizationUrl;
    if(completed.has(url)){apply(element,completed.get(url));return;}
    if(pending.has(url)){pending.get(url).push(element);return;}
    pending.set(url,[element]);waiting.push(url);pump();
  }
  if('IntersectionObserver' in window) {
    const observer=new IntersectionObserver(entries=>{
      for(const entry of entries) if(entry.isIntersecting){
        observer.unobserve(entry.target);enqueue(entry.target);
      }
    },{rootMargin:'150px'});
    elements.forEach(el=>observer.observe(el));
  } else elements.forEach(enqueue);
})();
