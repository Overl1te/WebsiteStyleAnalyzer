"""Structural gate only; does not certify the quality of browser evidence."""
import json, sys
from pathlib import Path
CATEGORIES = 'colors typography spacing layout borders shadows effects media motion breakpoints components'.split()
KINDS = {'scene','component','state','viewport','asset','transition'}

def validate(data):
    errors=[]
    gate=data.get('coverageGate')
    if not isinstance(gate,dict): return ['Missing coverageGate: report is not implementation-ready.']
    if gate.get('readiness')!='READY_FOR_IMPLEMENTATION': errors.append('Readiness is not READY_FOR_IMPLEMENTATION.')
    if gate.get('blockers')!=[]: errors.append('Unresolved or unrecorded blockers.')
    def rowcheck(row,label):
        if row.get('status') not in ('covered','not_applicable'): errors.append(f'{label}: insufficient coverage')
        refs=row.get('evidenceRefs');
        if not isinstance(refs,list) or not refs or not all(isinstance(x,str) and x.strip() for x in refs): errors.append(f'{label}: missing evidence refs')
        if row.get('status')=='not_applicable' and not row.get('reason'): errors.append(f'{label}: no justification')
    inventory=gate.get('inventory',[])
    if not isinstance(inventory,list): return errors+['Invalid inventory']
    if not inventory: errors.append('Empty inventory')
    ids=set(); kinds=set()
    for row in inventory:
        id=row.get('id');kind=row.get('kind');kinds.add(kind)
        if not id or id in ids: errors.append('Missing/duplicate inventory ID')
        ids.add(id)
        if kind not in KINDS: errors.append(f'{id}: invalid kind')
        if row.get('required') is not False: rowcheck(row,id)
        elif not row.get('reason'): errors.append(f'{id}: optional without rationale')
    for kind in ('scene','component','state','viewport','asset','transition'):
        if kind not in kinds: errors.append(f'Inventory missing {kind} (record justified not_applicable if absent)')
    categories=gate.get('categories',{})
    profiles=data.get('profiles',[])
    for key in CATEGORIES:
        row=categories.get(key,{})
        rowcheck(row,key)
        if row.get('status')=='covered' and not any(p.get('tokens',{}).get(key) for p in profiles): errors.append(f'{key}: no tokens')
    motion=gate.get('motion',[]); byid={r.get('id'):r for r in motion}
    if len(byid)!=len(motion): errors.append('Duplicate motion ID')
    effects=data.get('motionHandoff',{}).get('effects',[])
    for effect in effects:
        if effect.get('priority') in ('P0','P1') and effect.get('selected',True):
            id=effect.get('id');row=byid.get(id,{})
            if row.get('priority')!=effect.get('priority') or row.get('required') is not True: errors.append(f'{id}: missing/mismatched required motion record')
            rowcheck(row,id)
            if row.get('status')!='covered': errors.append(f'{id}: mandatory effect must be covered')
    for row in motion:
        if row.get('required') or row.get('priority') in ('P0','P1'): rowcheck(row,row.get('id'))
    if not effects and categories.get('motion',{}).get('status')!='not_applicable': errors.append('No motion handoff inventory')
    if not data.get('cssFidelity',{}).get('specimens'): errors.append('Missing CSS specimens')
    errors.extend(validate_sources(data))
    errors.extend(validate_scroll(data))
    return errors

def validate_sources(data):
    errors=[]
    def refs(v): return isinstance(v,list) and bool(v) and all(isinstance(x,str) and x.strip() for x in v)
    def covered(row,label):
        if row.get('status') not in ('covered','not_applicable'): errors.append(f'{label}: source coverage incomplete')
        if not refs(row.get('evidenceRefs')): errors.append(f'{label}: missing evidence refs')
        if row.get('status')=='not_applicable' and not row.get('reason'): errors.append(f'{label}: no justification')
    sa=data.get('sourceAnalysis',{})
    profiles=sa.get('profiles',[])
    if not isinstance(profiles,list) or not profiles: return ['Missing sourceAnalysis.profiles']
    ids=[r.get('profileId') for r in profiles]
    expected=[p.get('id') for p in data.get('profiles',[])]
    if len(set(ids))!=len(ids) or set(ids)!=set(expected): errors.append('Source profile IDs do not match design profiles')
    effects=data.get('motionHandoff',{}).get('effects',[])
    specimens=data.get('cssFidelity',{}).get('specimens',[])
    for profile in profiles:
        pid=profile.get('profileId')
        cats=profile.get('categories',{})
        for k in ('html','css','javascript','assets','runtimeMapping'):
            covered(cats.get(k,{}),f'{pid}/{k}')
        resources=profile.get('resources',[])
        if not resources: errors.append(f'{pid}: empty source resource inventory')
        seen=set(); kinds=set()
        for r in resources:
            rid=r.get('id'); kind=r.get('kind'); label=f'{pid}/{rid}'
            if not rid or rid in seen: errors.append(f'{label}: missing/duplicate resource ID')
            seen.add(rid)
            if kind not in ('html','css','javascript','asset','config','map','other'): errors.append(f'{label}: invalid kind')
            if not r.get('location') or not refs(r.get('evidenceRefs')): errors.append(f'{label}: missing source location/evidence')
            if not isinstance(r.get('relevant'),bool): errors.append(f'{label}: relevance not declared')
            if r.get('relevant') is not False:
                if r.get('status')!='reviewed': errors.append(f'{label}: relevant source not reviewed')
                else: kinds.add(kind)
            elif not r.get('reason'): errors.append(f'{label}: excluded without rationale')
        for category,kind in [('html','html'),('css','css'),('javascript','javascript'),('assets','asset')]:
            if cats.get(category,{}).get('status')=='covered' and kind not in kinds: errors.append(f'{pid}/{category}: no reviewed resource')
        mappings=profile.get('mappings',[]); byid={r.get('id'):r for r in mappings}
        if len(byid)!=len(mappings): errors.append(f'{pid}: duplicate mapping ID')
        required=[(e.get('id'),'motion') for e in effects if e.get('profileId')==pid and e.get('priority') in ('P0','P1') and e.get('selected',True)]
        required += [(e.get('id'),'css') for e in specimens if e.get('profileId')==pid and e.get('selected',True)]
        for mid,kind in required:
            m=byid.get(mid,{})
            if m.get('kind')!=kind or m.get('status')!='covered' or not m.get('mechanism') or not refs(m.get('sourceRefs')) or not refs(m.get('runtimeRefs')): errors.append(f'{pid}/{mid}: missing or incomplete source/runtime mapping')
    return errors

def validate_scroll(data):
    errors=[]
    def refs(v): return isinstance(v,list) and bool(v) and all(isinstance(x,str) and x.strip() for x in v)
    profiles=data.get('scrollChoreography',{}).get('profiles',[])
    expected={p.get('id') for p in data.get('profiles',[])}
    if not profiles or {p.get('profileId') for p in profiles}!=expected or len(profiles)!=len(expected): return ['Missing or mismatched scrollChoreography.profiles']
    scenes=[r for r in data.get('coverageGate',{}).get('inventory',[]) if r.get('kind')=='scene' and r.get('required') is not False and r.get('status')!='not_applicable']
    if any(r.get('profileId') not in expected for r in scenes): errors.append('Scene inventory requires valid profileId')
    effects=data.get('motionHandoff',{}).get('effects',[])
    for p in profiles:
        pid=p.get('profileId'); valid={e.get('id') for e in effects if e.get('profileId')==pid}; sections=p.get('sections',[]); seen=set(); scene_ids=set()
        if not refs(p.get('discoveryRefs')): errors.append(f'{pid}: missing scroll discovery evidence')
        if not isinstance(p.get('candidates'),list): errors.append(f'{pid}: missing candidate ledger')
        for r in sections:
            sid=r.get('id'); label=f'{pid}/{sid}'; scene_ids.add(r.get('sceneId'))
            if not sid or sid in seen: errors.append(f'{label}: missing/duplicate section ID')
            seen.add(sid)
            if not r.get('locator') or not r.get('viewport') or not refs(r.get('evidenceRefs')) or r.get('status')!='covered' or not all(r.get(k) is True for k in ('forward','reverse','entry','exit')): errors.append(f'{label}: incomplete scroll traversal/evidence')
            ids=r.get('effectIds',[])
            if r.get('outcome') not in ('motion','no_motion') or not isinstance(ids,list) or bool(ids)!=(r.get('outcome')=='motion') or not set(ids)<=valid: errors.append(f'{label}: invalid motion reconciliation')
        for r in scenes:
            if r.get('profileId')==pid and r.get('id') not in scene_ids: errors.append(f'{pid}/{r.get("id")}: scene missing scroll ledger')
        candidate_ids=set()
        for c in p.get('candidates',[]):
            cid=c.get('id'); label=f'{pid}/{cid}'; ids=c.get('effectIds',[])
            if not cid or cid in candidate_ids or c.get('sectionId') not in seen or not refs(c.get('sourceRefs')) or not refs(c.get('runtimeRefs')): errors.append(f'{label}: missing candidate mapping/evidence')
            candidate_ids.add(cid)
            if c.get('status')=='mapped':
                if not ids or not set(ids)<=valid: errors.append(f'{label}: candidate missing valid M-ID')
            elif c.get('status')=='not_motion':
                if ids or not c.get('reason'): errors.append(f'{label}: unexplained exclusion')
            else: errors.append(f'{label}: unresolved motion candidate')
    return errors

if __name__=='__main__':
    if len(sys.argv)!=2: sys.exit('Usage: python check_coverage.py design-tokens.json')
    try: errors=validate(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')))
    except (ValueError, OSError, TypeError, AttributeError, KeyError) as exc: sys.exit(f'Invalid input: {exc}')
    if errors:
        print('NOT READY (structural gate):\n- '+'\n- '.join(errors));sys.exit(1)
    print('Structural gate passed. Manual evidence/visual coverage review remains mandatory.')
