import json,sys
CH={c['chunk_id']:c for c in json.load(open('/tmp/mun/chunks.json'))['chunks']}
def line_with(text,needle):
    for l in text.split('\n'):
        if needle in l: return l.strip()
    return None
def build(cid,rules,extra_cond=()):
    ch=CH[cid]; out=[]; miss=[]
    for r in rules:
        q=line_with(ch['text'],r['needle'])
        if not q: miss.append(r['needle']); continue
        out.append({'metric':r['metric'],'metric_key':r['metric_key'],'value':r['value'],'unit':r['unit'],
                    'clause_id':r['clause'],'conditions':list(r.get('conditions',[]))+list(extra_cond),'quote':q})
    return {'chunk_id':cid,'clause_id':ch['clause_id'],'rules':out},miss
SPEC={
'c002':[
 dict(needle='The rear yard setback is five feet for an accessory building',metric='rear yard setback',metric_key='rear_yard',value=5,unit='feet',clause='25-2-555(B)',conditions=['accessory building not more than one story or 15 feet in height']),
 dict(needle='the minimum site area is 18,675 square feet',metric='minimum site area',metric_key='lot_area',value=18675,unit='square feet',clause='25-2-555(C)',conditions=['retirement housing (small site) use']),
 dict(needle='not more than 122 dwelling units',metric='maximum dwelling units',metric_key='dwelling_units',value=122,unit='dwelling units',clause='25-2-555(C)(2)',conditions=['retirement housing (small site) use']),
 dict(needle='at least 6,225 square feet of site area',metric='site area per dwelling unit',metric_key='lot_area',value=6225,unit='square feet',clause='25-2-555(C)(3)',conditions=['retirement housing (small site) use']),
],
'c003':[
 dict(needle='minimum lot area is 5,750 square feet',metric='minimum lot area',metric_key='lot_area',value=5750,unit='square feet',clause='25-2-773(B)(1)',conditions=['duplex, two-unit, three-unit residential use']),
 dict(needle='minimum front yard setback is 15 feet',metric='minimum front yard setback',metric_key='front_yard',value=15,unit='feet',clause='25-2-773(B)(2)',conditions=['duplex, two-unit, three-unit residential use']),
 dict(needle='five feet when the lot is adjacent to',metric='minimum rear yard setback',metric_key='rear_yard',value=5,unit='feet',clause='25-2-773(B)(3)(b)',conditions=['lot adjacent to an alley or to a multifamily-or-less-restrictive lot']),
 dict(needle='on a Level 1 street is the greater of five feet',metric='minimum street-side yard setback',metric_key='street_side_yard',value=5,unit='feet',clause='25-2-773(B)(4)(a)',conditions=['corner lot on a Level 1 street','greater of 5 ft from property line or 10 ft from curb']),
 dict(needle='is 10 feet from the property line',metric='minimum street-side yard setback',metric_key='street_side_yard',value=10,unit='feet',clause='25-2-773(B)(4)(b)',conditions=['corner lot on a Level 2, 3 or 4 street']),
 dict(needle='minimum number of street-facing entrances is one',metric='minimum street-facing entrances',metric_key='entrances',value=1,unit='entrances',clause='25-2-773(B)(5)',conditions=['duplex, two-unit, three-unit residential use']),
 dict(needle='maximum building coverage is 40 percent',metric='maximum building coverage',metric_key='building_coverage',value=40,unit='percent',clause='25-2-773(B)(6)',conditions=['duplex, two-unit, three-unit residential use']),
 dict(needle='maximum impervious cover is 45 percent',metric='maximum impervious cover',metric_key='impervious_cover',value=45,unit='percent',clause='25-2-773(B)(7)',conditions=['duplex, two-unit, three-unit residential use']),
 dict(needle='The maximum floor-to-area ratio for the site is the greater of 0.55',metric='maximum floor-to-area ratio for the site',metric_key='far',value=0.55,unit='ratio',clause='25-2-773(E)(3)',conditions=['duplex or two-unit use','greater of 0.55 or 3,200 square feet','inside the Subchapter F 1.2.1 area']),
 dict(needle='The maximum floor-to-area ratio for the site is the greater of 0.65',metric='maximum floor-to-area ratio for the site',metric_key='far',value=0.65,unit='ratio',clause='25-2-773(E)(3)',conditions=['three-unit use','greater of 0.65 or 4,350 square feet','inside the Subchapter F 1.2.1 area']),
 dict(needle='a dwelling unit may not exceed the greater of 0.4',metric='maximum dwelling unit size',metric_key='unit_size',value=0.4,unit='ratio',clause='25-2-773(E)(3)',conditions=['greater of 0.4 or 2,300 square feet','not an existing dwelling unit']),
 dict(needle='must be at least 15 feet from the front lot line',metric='porch setback from front lot line',metric_key='front_yard',value=15,unit='feet',clause='25-2-773(C)(1)(b)',conditions=['porch projecting into the front yard']),
 dict(needle='must be at least 13 feet from the front lot line',metric='porch roof setback from front lot line',metric_key='front_yard',value=13,unit='feet',clause='25-2-773(C)(1)(c)',conditions=['porch roof or overhang']),
 dict(needle='Impervious cover in a front yard may not exceed 40 percent',metric='front yard impervious cover',metric_key='impervious_cover',value=40,unit='percent',clause='25-2-773(C)(2)',conditions=['front yard']),
 dict(needle='Not more than four parking spaces',metric='parking spaces in front street yard',metric_key='other',value=4,unit='parking spaces',clause='25-2-773(C)(2)',conditions=['front street yard, or front plus side street yard on a corner lot']),
],
'c004':[
 dict(needle='The minimum front yard setback is the lesser of',metric='minimum front yard setback',metric_key='front_yard',value=None,unit='feet',clause='25-2-778(B)',conditions=['single-family residential use','lesser of the 25-2-492 setback or the average under (D)/(E)']),
 dict(needle='the minimum front yard setback of the interior lot is equal to the average',metric='minimum front yard setback (interior lot, both sides developed)',metric_key='front_yard',value=None,unit='feet',clause='25-2-778(D)(1)',conditions=['average of the setbacks of the principal structures on the side lots']),
],'c005':[
 dict(needle='A lot must be at least 1,800 square feet',metric='lot area',metric_key='lot_area',value=1800,unit='square feet',clause='25-2-779(F)(1)',conditions=['at least 1,800 and less than 5,750 square feet']),
 dict(needle='on a Level 1 street is the greater of five feet',metric='minimum street side yard setback',metric_key='street_side_yard',value=5,unit='feet',clause='25-2-779(F)(4)(a)(i)',conditions=['Level 1 street','greater of 5 ft from property line or 10 ft from curb']),
 dict(needle='on a Level 2, Level 3, or Level 4 street is 10 feet',metric='minimum street side yard setback',metric_key='street_side_yard',value=10,unit='feet',clause='25-2-779(F)(4)(a)(ii)',conditions=['Level 2, 3 or 4 street']),
 dict(needle='five feet;',metric='minimum side yard setback',metric_key='interior_side_yard',value=5,unit='feet',clause='25-2-779(F)(4)(b)(i)',conditions=['zero feet in the flag-lot and shared-line cases']),
 dict(needle='10 feet; or',metric='minimum front yard setback',metric_key='front_yard',value=10,unit='feet',clause='25-2-779(F)(4)(c)(i)',conditions=['five feet if the lot is a flag lot']),
 dict(needle='five feet; or',metric='minimum rear yard setback',metric_key='rear_yard',value=5,unit='feet',clause='25-2-779(F)(4)(d)(i)',conditions=['zero feet for a shared rear line with a small re-subdivision']),
 dict(needle='Building cover limits do not apply',metric='maximum building coverage',metric_key='building_coverage',value=None,unit='percent',clause='25-2-779(G)',conditions=['SF-3 or more restrictive']),
 dict(needle='The maximum impervious cover is the maximum allowed',metric='maximum impervious cover',metric_key='impervious_cover',value=None,unit='percent',clause='25-2-779(H)',conditions=['inherits the base district maximum']),
 dict(needle='The gross floor area may not exceed the greater of 1,650',metric='gross floor area',metric_key='gfa',value=1650,unit='square feet',clause='25-2-779(J)',conditions=['inside the Subchapter F 1.2.1 area','greater of 1,650 sq ft or FAR 0.55']),
 dict(needle='The maximum unit size is 2,300 square feet',metric='maximum unit size',metric_key='unit_size',value=2300,unit='square feet',clause='25-2-779(J)',conditions=[]),
 dict(needle='Subchapter F (Residential Design and Compatibility Standards) does not apply',metric='Subchapter F applicability',metric_key='other',value=None,unit=None,clause='25-2-779(I)',conditions=['except as provided in Subsection (J)']),
 dict(needle='may project two feet into a required yard',metric='projection into a required yard',metric_key='projection',value=2,unit='feet',clause='25-2-779(F)(6)',conditions=['eaves, sills, chimneys and similar features']),
 dict(needle='A one-story uncovered porch, stoop, or steps may project three feet',metric='projection into a required yard',metric_key='projection',value=3,unit='feet',clause='25-2-779(F)(6)',conditions=['one-story uncovered porch, stoop or steps']),
],
'c006':[
 dict(needle='may project two feet into a required yard',metric='projection into a required yard',metric_key='projection',value=2,unit='feet',clause='25-2-513(B)',conditions=['window sill, belt course, cornice, flue, chimney, eave, box window, cantilevered bay window']),
 dict(needle='may project three feet into a required yard',metric='projection into a required yard',metric_key='projection',value=3,unit='feet',clause='25-2-513(C)',conditions=['uncovered steps, porch or stoop not more than three feet above ground']),
 dict(needle='does not extend more than three feet into a side yard setback',metric='ramp encroachment into a side yard',metric_key='projection',value=3,unit='feet',clause='25-2-513(H)(3)(b)',conditions=['ramp for a person with a disability']),
 dict(needle='is no wider than 48 inches',metric='ramp width',metric_key='other',value=48,unit='inches',clause='25-2-513(H)(2)(a)',conditions=['landing for turns may be up to 60 inches']),
],
}

if __name__=='__main__':
    cid=sys.argv[1]; pass_=sys.argv[2]
    rules=SPEC[cid]
    if pass_=='B': rules=list(reversed(rules))
    doc,miss=build(cid,rules,extra_cond=('pass %s'%pass_,))
    json.dump(doc,open('/tmp/zx/self/%s_%s.json'%(pass_,cid),'w'),indent=1)
    bad=[r for r in doc['rules'] if r['quote'] not in CH[cid]['text']]
    print(cid,pass_,'rules',len(doc['rules']),'missing_needles',miss,'non_verbatim',len(bad))
