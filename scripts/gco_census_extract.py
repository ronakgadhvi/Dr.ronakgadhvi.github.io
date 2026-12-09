import json, pathlib, collections, openpyxl
fields=['No_HH','TOT_P','TOT_M','TOT_F','P_06','P_LIT','P_ILL','TOT_WORK_P','MAINWORK_P','MARGWORK_P','NON_WORK_P','MAIN_CL_P','MARG_CL_P','MAIN_AL_P','MARG_AL_P']
out={'year':2011,'source':'Registrar General and Census Commissioner India, Primary Census Abstract','sources':json.load(open('census-input/sources.json')),'fields':fields,'villages':{},'districts':{},'subdistricts':{}}
levels=collections.Counter()
for p in sorted(pathlib.Path('census-input').glob('*.xlsx')):
 for s in openpyxl.load_workbook(p,read_only=True,data_only=True):
  it=s.values; h=next(it); assert all(f in h for f in fields)
  for row in it:
   r=dict(zip(h,row)); level=str(r['Level']).strip().upper(); levels[level]+=1
   if str(r['State']).strip()!='24': continue
   if level=='VILLAGE': target=out['villages']; key=str(r['Town/Village']).zfill(6)
   elif level=='DISTRICT' and r['TRU']=='Total': target=out['districts']; key=str(r['District']).zfill(3)
   elif level in ('SUB-DISTRICT','SUBDISTRICT','SUB DISTRICT') and r['TRU']=='Total': target=out['subdistricts']; key=str(r['Subdistt']).zfill(5)
   else: continue
   vals=[int(r[f]) for f in fields]
   assert min(vals)>=0 and vals[1]==vals[2]+vals[3] and vals[1]==vals[5]+vals[6] and vals[1]==vals[7]+vals[10]
   record={'name':str(r['Name']).strip(),'district':str(r['District']),'subdistrict':str(r['Subdistt']),'values':vals,'catalog':p.stem}
   assert key not in target or target[key]==record, (key,level)
   target[key]=record
print('Levels',levels)
print('Records',[(k,len(out[k])) for k in ['villages','districts','subdistricts']])
assert len(out['districts'])==26
assert sum(r['values'][1] for r in out['districts'].values())==60439692
assert len(out['villages'])>17000
pathlib.Path('census-screening.json').write_text(json.dumps(out,separators=(',',':')))
