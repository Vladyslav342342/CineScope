(() => {
  const $=id=>document.getElementById(id);
  const c=JSON.parse($('cinema-data').textContent), l=c.labels;
  const dialog=$('cinema'), video=$('film'), sound=$('sound'), quality=$('quality'), captions=$('captions'), speed=$('speed');
  const names={en:'English',de:'Deutsch',uk:'Українська',pl:'Polski',original:l.original};
  const title=()=>document.querySelector('.details-info h1').textContent;
  let versions=[], subs=[], blobs=[], current=null, saved=null, demo=false, generation=0;
  function show(view,name){
    for(const id of ['film','where','trailer']) $(id+'-view').hidden=id!==view;
    $('cinema-title').textContent=name;
    dialog.showModal();
  }
  $('cinema-close').onclick=()=>dialog.close();
  dialog.addEventListener('click',e=>{
    if(e.target!==dialog)return;
    const r=dialog.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();
  });
  function reset(){
    generation++;
    video.onloadedmetadata=null;video.onerror=null;video.pause();video.removeAttribute('src');video.replaceChildren();video.load();
    video.hidden=true;$('film-tools').hidden=true;$('film-error').hidden=true;
    current=null;saved=null;versions=[];subs=[];
    blobs.forEach(url=>URL.revokeObjectURL(url));blobs=[];
  }
  dialog.onclose=()=>{$('yt-frame').replaceChildren();reset();};
  const heart=$('heart');
  if(heart)heart.form.onsubmit=async e=>{
    e.preventDefault();
    const status=$('heart-status');
    heart.disabled=true;
    try{
      const response=await fetch(heart.form.action,{method:'POST',body:new FormData(heart.form),headers:{Accept:'application/json'}});
      const {favorite}=await response.json();
      if(typeof favorite!=='boolean')throw Error();
      heart.setAttribute('aria-pressed',String(favorite));
      const icon=heart.querySelector('span');
      icon.textContent=favorite?'♥':'♡';
      heart.querySelector('b').textContent=favorite?heart.dataset.remove:heart.dataset.add;
      status.textContent=favorite?l.added:l.removed;
      if(!matchMedia('(prefers-reduced-motion: reduce)').matches)
        icon.animate([{transform:'scale(1)'},{transform:'scale(1.65) rotate(-12deg)'},{transform:'scale(1)'}],{duration:420});
    }catch{status.textContent=l.failed}finally{heart.disabled=false}
  };
  const form=$('translate-film');
  if(form)form.onsubmit=async e=>{
    e.preventDefault();
    const button=form.querySelector('button'),status=form.querySelector('small');
    button.disabled=true;status.textContent='…';
    try{
      const data=await fetch(form.action,{method:'POST',body:new FormData(form)}).then(r=>r.json());
      if(data.description){
        document.querySelector('[data-localized-description]').textContent=data.description;
        document.querySelector('.details-hero').dataset.manual='1';
      }
      status.textContent=data.error||'✓';
    }catch{status.textContent=l.failed}finally{button.disabled=false}
  };
  $('trailer-open').onclick=async()=>{
    show('trailer',l.trailer+' · '+title());
    const box=$('yt-frame'), ticket=generation;
    box.textContent='…';
    if(!c.yt){
      try{
        const r=await fetch(c.lookup);
        if(!r.ok)throw Error();
        c.yt=(await r.json()).key;
      }catch{if(ticket===generation)box.textContent=l.failed;return}
    }
    if(ticket!==generation||!dialog.open)return;
    if(!c.yt){box.textContent=l.noTrailer;return}
    $('trailer-view').querySelector('a').href='https://www.youtube.com/watch?v='+c.yt;
    const frame=document.createElement('iframe');
    frame.title=l.trailer;frame.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';
    frame.allowFullscreen=true;frame.referrerPolicy='strict-origin-when-cross-origin';
    frame.src='https://www.youtube-nocookie.com/embed/'+c.yt+'?'+new URLSearchParams({autoplay:1,playsinline:1,hl:c.lang,cc_lang_pref:c.lang,cc_load_policy:1});
    $('yt-frame').replaceChildren(frame);
  };
  function options(select,items,preferred){
    select.replaceChildren(...items.map(([v,label])=>new Option(label,v)));
    if(items.some(([v])=>v===preferred))select.value=preferred;
    select.disabled=items.length<2;
  }
  function applySubs(){
    Array.from(video.textTracks).forEach((track,i)=>track.mode=String(i)===captions.value?'showing':'disabled');
  }
  function tracks(preferred){
    video.replaceChildren();
    subs.forEach(s=>{
      const el=document.createElement('track');
      el.kind='subtitles';el.srclang=s.lang||'und';el.label=s.label;el.src=s.url;
      video.appendChild(el);
    });
    options(captions,[['off',l.off],...subs.map((s,i)=>[String(i),s.label])],preferred);
    applySubs();
  }
  function switchFile(){
    const next=versions[Number(quality.value)];
    if(!next||next===current)return;
    const id=++generation;
    if(current&&video.readyState>=1)saved={time:video.currentTime,playing:!video.paused};
    current=next;
    video.hidden=false;$('film-tools').hidden=false;$('film-error').hidden=true;
    video.onerror=()=>{if(id===generation)$('film-error').hidden=false;};
    video.onloadedmetadata=()=>{
      if(id!==generation)return;
      if(saved&&saved.time>0)video.currentTime=Math.min(saved.time,video.duration||saved.time);
      video.playbackRate=Number(speed.value);applySubs();
      if(!saved||saved.playing)video.play().catch(()=>{});
      saved=null;
    };
    video.src=next.url;video.load();
  }
  function resolutions(){
    const rows=versions.map((v,i)=>[v,i]).filter(([v])=>v.lang===sound.value).sort(([a],[b])=>b.height-a.height);
    const best=rows.find(([v])=>v.height===current?.height)||rows[0];
    options(quality,rows.map(([v,i])=>[String(i),v.label]),String(best[1]));
    switchFile();
  }
  function load(entries,isDemo=false){
    demo=isDemo;
    $('cinema-title').textContent=demo?l.demo+' · Last Orbit':title();
    entries.forEach(({name,url})=>{
      const lang=name.toLowerCase().match(/(?:^|[. _-])(en|de|pl|uk)(?=[. _-])/i)?.[1];
      if(/\.vtt$/i.test(name)){subs.push({lang,label:names[lang]||name,url});return;}
      if(!/\.(mp4|webm)$/i.test(name))return;
      const height=Number(name.match(/(?:^|[. _-])(\d{3,4})p(?=[. _-])/i)?.[1]||0);
      versions.push({lang:lang||'original',url,height,label:height?height+'p':name});
    });
    if(!versions.length){$('film-error').hidden=true;return;}
    const idx=subs.findIndex(s=>s.lang===c.lang);
    tracks(idx<0?'off':String(idx));
    options(sound,[...new Set(versions.map(v=>v.lang))].map(k=>[k,names[k]]),c.lang);
    resolutions();
  }
  sound.onchange=resolutions;quality.onchange=switchFile;
  speed.onchange=()=>{video.playbackRate=Number(speed.value);};
  captions.onchange=applySubs;
  $('film-open').onclick=()=>{show('film',title());load(c.media);};
  $('pick').onclick=()=>$('videos').click();
  $('videos').onchange=e=>{
    const files=[...e.target.files];e.target.value='';
    if(!files.length)return;
    const hasVideo=files.some(f=>/\.(mp4|webm)$/i.test(f.name));
    if(hasVideo)reset();
    const entries=files.map(f=>{const url=URL.createObjectURL(f);blobs.push(url);return {name:f.name,url};});
    if(!hasVideo&&current){
      const offset=subs.length;
      for(const entry of entries)if(/\.vtt$/i.test(entry.name))subs.push({url:entry.url,label:entry.name});
      tracks(String(offset));return;
    }
    load(entries);
    if(!versions.length)$('film-error').hidden=false;
  };
  $('demo').onclick=()=>{
    reset();
    const entries=[720,360].map(h=>({name:'original-'+h+'p.mp4',url:c.demo+h+'.mp4'}));
    for(const lang of ['en','pl','de','uk'])entries.push({name:lang+'.vtt',url:c.demo+lang+'.vtt'});
    load(entries,true);
  };
  $('where-open').onclick=async()=>{
    show('where',l.where+' · '+title());
    const box=$('platforms');box.textContent='…';
    try{
      const data=await fetch(c.providers).then(r=>r.json());
      box.replaceChildren();
      for(const [type,platforms] of Object.entries(data.groups)){
        const line=document.createElement('p');line.textContent=l[type]+' · '+platforms.join(', ');box.append(line);
      }
      if(!box.children.length)box.textContent=l.empty;
      if(data.link){const a=document.createElement('a');a.href=data.link;a.target='_blank';a.rel='noopener';a.textContent='TMDB ↗';box.append(a);}
    }catch{box.textContent=l.empty;}
  };
})();
