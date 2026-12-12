// Read-only browser evaluate helper. Metadata, not source bodies or a full network log.
() => {
  const clean = (url) => {
    if (!url) return null;
    try { const u = new URL(url, location.href); if (!['https:', 'http:', 'file:'].includes(u.protocol)) return u.protocol; u.username=''; u.password=''; u.search=''; u.hash=''; return u.href; } catch { return null; }
  };
  return {
    page: clean(location.href),
    scripts: [...document.scripts].map((s,i)=>({index:i,src:clean(s.src),type:s.type||'classic',inline:!s.hasAttribute('src'),inlineLength:s.hasAttribute('src')?0:s.textContent.length,async:s.async,defer:s.defer})),
    links: [...document.querySelectorAll('link[rel]')].map(l=>({rel:l.rel,href:clean(l.href),as:l.as,type:l.type})),
    styleSheets: [...document.styleSheets].map(s=>({href:clean(s.href),disabled:s.disabled,media:s.media.mediaText,rules:(()=>{try{return s.cssRules.length}catch{return null}})()})),
    resources: performance.getEntriesByType('resource').map(r=>({url:clean(r.name),initiator:r.initiatorType,startMs:r.startTime,durationMs:r.duration,transferSize:r.transferSize,decodedBodySize:r.decodedBodySize})),
    media: [...document.querySelectorAll('img,video,audio,source,iframe,canvas,svg')].map(e=>({tag:e.localName,src:clean(e.currentSrc||e.getAttribute('src')),poster:clean(e.getAttribute('poster')),width:e.videoWidth||e.naturalWidth||e.width?.baseVal?.value||e.clientWidth,height:e.videoHeight||e.naturalHeight||e.height?.baseVal?.value||e.clientHeight,autoplay:e.autoplay??null,loop:e.loop??null})),
    limitations:['URLs omit queries/fragments/credentials; use authorized browser Network for exact resource retrieval.','Resource Timing is buffered and does not expose body, full initiator chain or all requests. Capture network from navigation and repeat per state.','Inline source contents, CSS rules, runtime traces and source review require separate collection.']
  };
}
