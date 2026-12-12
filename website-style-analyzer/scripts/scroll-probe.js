// Read-only browser evaluate function. Repeat around real input; keep snapshots as evidence.
(options = {}) => {
  const keys = ['position','top','bottom','display','overflow-x','overflow-y','width','height','min-height','max-height','flex-basis','flex-direction','transform','translate','rotate','scale','opacity','visibility','clip-path','mask-image','mask-position','background-position','object-position','scroll-snap-type','animation-name','animation-timeline','transition-property','will-change'];
  const bounds = e => {const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height];};
  const path = e => {const a=[];for(;e&&e.nodeType===1;e=e.parentElement){let i=1;for(let n=e.previousElementSibling;n;n=n.previousElementSibling)i++;a.unshift(`${e.localName}:nth-child(${i})`);}return a.join(' > ');};
  const all=[...document.querySelectorAll('*')];
  const explicit=new Set((options.selectors||[]).flatMap(s=>[...document.querySelectorAll(s)]));
  const rows=[];
  for(const e of all){
    const c=getComputedStyle(e),r=e.getBoundingClientRect(), reasons=[];
    if(c.display==='none')continue;
    if(['sticky','fixed'].includes(c.position))reasons.push('pin-or-fixed');
    if(r.height>innerHeight*1.4 && !['html','body'].includes(e.localName))reasons.push('tall-wrapper');
    if(r.width>innerWidth*1.15||e.scrollWidth>e.clientWidth+8)reasons.push('wide-or-overflow-track');
    if(c.transform!=='none'||(c.translate&&c.translate!=='none')||/transform/.test(c.willChange))reasons.push('transform');
    if(/auto|scroll/.test(c.overflowY+' '+c.overflowX)&&(e.scrollHeight>e.clientHeight+8||e.scrollWidth>e.clientWidth+8))reasons.push('nested-scroll');
    if(c.scrollSnapType!=='none')reasons.push('snap');
    if(e.matches('section,article,main,[role=region]'))reasons.push('structural-region');
    if(e.matches('video,canvas,svg'))reasons.push('visual-media');
    if(!reasons.length&&!explicit.has(e))continue;
    if(explicit.has(e))reasons.push('explicit');
    rows.push({path:path(e),id:e.id||null,classes:e.getAttribute('class'),parent:e.parentElement?path(e.parentElement):null,reasons,rect:bounds(e),scroll:[e.scrollLeft,e.scrollTop,e.scrollWidth,e.scrollHeight,e.clientWidth,e.clientHeight],offset:[e.offsetWidth??null,e.offsetHeight??null],css:Object.fromEntries(keys.map(k=>[k,c.getPropertyValue(k)])),variables:Object.fromEntries((options.variables||[]).map(k=>[k,c.getPropertyValue(k)])),inline:e.getAttribute('style'),media:e instanceof HTMLMediaElement?{time:e.currentTime,paused:e.paused,ready:e.readyState}:null});
  }
  const root=document.scrollingElement;
  return {timestamp:performance.now(),url:location.href,viewport:[innerWidth,innerHeight],reducedMotion:matchMedia('(prefers-reduced-motion: reduce)').matches,scroll:[scrollX,scrollY],root:root?{scroll:[root.scrollLeft,root.scrollTop],size:[root.scrollWidth,root.scrollHeight]}:null,nativeAnimationCount:document.getAnimations().length,rows,limitations:['Heuristic top-level DOM scan; include explicit selectors for small/offscreen/nested targets and inspect shadow trees and frames separately.','A zero animation count or no candidate is not evidence of no motion. Compare states across actual input, screenshots and source.']};
}
