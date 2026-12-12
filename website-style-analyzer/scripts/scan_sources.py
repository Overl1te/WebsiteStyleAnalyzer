"""Index candidate visual mechanisms in local, authorized source files. No execution/network.
Results are leads, not evidence that a mechanism executes. No raw source snippets emitted.
"""
import bisect, hashlib, json, re, sys
from pathlib import Path

PATTERNS = {
    'scroll-geometry': r'\b(?:getBoundingClientRect|offsetHeight|offsetWidth|clientHeight|clientWidth|scrollHeight|scrollWidth|innerHeight|innerWidth|scrollLeft|scrollTop|scrollY|scrollX|scrollingElement)\b',
    'scroll-state-mapping': r'\b(?:addEventListener\s*\(\s*[\"\']scroll[\"\']|Math\.(?:min|max|floor|round)|style\s*\.\s*(?:transform|translate|opacity|clipPath|setProperty)|translate(?:3d|X|Y)?\s*\(|classList\s*\.\s*(?:toggle|add|remove))',
    'pinned-layout': r'\bposition\s*:\s*(?:-webkit-)?(?:sticky|fixed)\b|\b(?:min-height|height|min-width|width)\s*:\s*(?:[2-9]\d{2,}|1\d{2,})\s*(?:dvh|svh|lvh|vh|vw|%)|\boverflow(?:-[xy])?\s*:\s*(?:hidden|clip|scroll|auto)|\bwill-change\s*:\s*transform',

    'scene-input': r'\b(?:wheel|touchstart|touchmove|pointermove|keydown|preventDefault|scrollTo|scrollIntoView|pushState|replaceState|scrollTop|scrollY|IntersectionObserver|ResizeObserver)\b',
    'animation-js': r'\b(?:requestAnimationFrame|cancelAnimationFrame|setTimeout|setInterval|Animation|KeyframeEffect|\.animate|\.getAnimations|\.setProperty|\.classList)\b',
    'motion-library-candidate': r'\b(?:gsap|ScrollTrigger|ScrollSmoother|Lenis|Swiper|framer-motion|motion-v|three|lottie|pixi|animejs)\b',
    'motion-css': r'@(?:keyframes|starting-style|scroll-timeline|view-timeline)\b|\b(?:animation(?:-[\w-]+)?|transition(?:-[\w-]+)?|scroll-snap-[\w-]+|view-timeline(?:-[\w-]+)?|scroll-timeline(?:-[\w-]+)?)\s*:',
    'visual-css': r'@(?:font-face|media|container|layer|import)\b|\b(?:font-family|font-variation-settings|font-size|clip-path|mask(?:-[\w-]+)?|filter|backdrop-filter|mix-blend-mode|perspective|transform(?:-origin)?|z-index|object-fit)\s*:',
    'media-rendering': r'\b(?:WebGLRenderingContext|WebGL2RenderingContext|webgl2?|getContext|drawImage|drawArrays|drawElements|uniform[1234]\w*|fragmentShader|vertexShader|currentTime|requestVideoFrameCallback|VideoTexture|autoplay|playsinline)\b|<(?:video|canvas|svg|source)\b',
    'dynamic-resources': r'\bimport\s*\(|\b(?:fetch|modulepreload|preload|loading|srcset|WebAssembly)\b|sourceMappingURL',
}
COMPILED = {k:re.compile(v,re.I) for k,v in PATTERNS.items()}
EXT = {'.php','.phtml','.twig','.liquid','.astro','.erb','.blade','.ejs','.hbs','.html','.htm','.css','.scss','.sass','.less','.js','.mjs','.cjs','.ts','.tsx','.jsx','.vue','.svelte','.json','.svg','.glsl','.vert','.frag','.wgsl','.map'}
SKIP = {'.git','node_modules','.venv','__pycache__'}

def scan(root, output):
    rows=[]
    paths=[root] if root.is_file() else sorted(root.rglob('*'))
    for p in paths:
        if not p.is_file() or p.is_symlink() or p.suffix.lower() not in EXT or any(x in SKIP for x in p.parts) or p.resolve()==output.resolve(): continue
        name=p.name if root.is_file() else p.relative_to(root).as_posix()
        try:
            raw=p.read_bytes(); text=raw.decode('utf-8-sig', errors='replace')
            starts=[0]+[m.end() for m in re.finditer('\n',text)]
            hits={}
            for label,pattern in COMPILED.items():
                count=0; samples=[]
                for m in pattern.finditer(text):
                    count+=1
                    if len(samples)<100:
                        line=bisect.bisect_right(starts,m.start()); samples.append({'line':line,'column':m.start()-starts[line-1]+1,'charOffset':m.start(),'marker':m.group(0)})
                if count: hits[label]={'count':count,'samples':samples,'truncated':count>len(samples)}
            rows.append({'path':name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'status':'indexed','candidates':hits})
        except OSError as exc: rows.append({'path':name,'status':'unreadable','reason':type(exc).__name__})
    return {'files':rows,'limitations':['Heuristic candidate index, not AST, full source review or runtime evidence.','Offsets refer to decoded text; maximum 100 samples per category per file. Review full source and follow imports/call sites.','Dependency directories, symlinks and non-listed file types omitted; separately inspect relevant dependencies and resources.']}

if __name__=='__main__':
    if len(sys.argv)!=3: sys.exit('Usage: python scan_sources.py <source-dir-or-file> <output.json>')
    root=Path(sys.argv[1]); out=Path(sys.argv[2]);
    if not root.exists(): sys.exit('Input does not exist')
    result=scan(root,out); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8'); print(f"Indexed {len(result['files'])} files; inspect candidates and confirm runtime.")
