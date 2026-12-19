import json,os
CH=json.load(open('/tmp/mun/chunks.json'))['chunks']
SCHEMA=json.load(open('/tmp/zx/schema.json'))
SPEC=json.dumps(SCHEMA['chunk_output'],indent=1)
A=("You are a zoning code analyst. Read the code chunk below and extract every requirement that fixes a number "
   "(a minimum, a maximum, a ratio, a percentage, a count). Work through the text from top to bottom.\n\n"
   "Return JSON only, no markdown fence, no commentary, matching this shape:\n"+SPEC+"\n\n"
   "Rules: every rule needs a quote copied character for character from the chunk text; if you cannot copy an exact span, leave the rule out. "
   "A dash or an empty table cell is null, never 0. Keep exceptions as separate rule records with their condition. "
   "metric_key must be one of the allowed values.\n\n"
   "CHUNK {cid} (clause {clause})\nBreadcrumb: {crumb}\n-----\n{text}\n-----\nJSON:")
B=("Act as a code reviewer auditing one chunk of the Austin Land Development Code. First identify each numbered or lettered "
   "provision that states a numeric standard, and for each one note whether it is a base standard, an exception, or a cross-reference to another section. "
   "Then produce the structured records.\n\n"
   "Output JSON only, no prose, matching this shape:\n"+SPEC+"\n\n"
   "Each record must quote the provision word for word from the chunk; a paraphrased or reconstructed quote is not acceptable, drop the record instead. "
   "An exception is its own record and its condition belongs in conditions. A dash or blank cell is null. "
   "metric_key must be one of the allowed values.\n\n"
   "CHUNK {cid} (clause {clause})\nBreadcrumb: {crumb}\n-----\n{text}\n-----\nJSON:")
for ch in CH:
    for tag,tpl in (('A',A),('B',B)):
        p=tpl.replace('{cid}',ch['chunk_id']).replace('{clause}',ch['clause_id']).replace('{crumb}',' > '.join(ch['breadcrumb'])).replace('{text}',ch['text'])
        open('/tmp/zx/prompts/%s_%s.txt'%(tag,ch['chunk_id']),'w').write(p)
print('prompts',len(CH)*2)
