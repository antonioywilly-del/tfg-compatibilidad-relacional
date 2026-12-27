import hashlib,json,os,runpy,zipfile,copy
from pathlib import Path
import xml.etree.ElementTree as ET
import openpyxl

root=Path(__file__).resolve().parent
candidate=root/'Variables_dtype_updated.xlsx'
source=root.parent.parent/'MANUAL/Dataset/Variables_dtype.xlsx'
spec=json.loads((root/'FORMULA_SPEC.json').read_text(encoding='utf-8'))
assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['source_sha256'], 'Source changed'
helper=runpy.run_path('C:/Users/Antonio Vera/.codex/plugins/cache/openai-primary-runtime/spreadsheets/26.1210.11222/skills/spreadsheets/container_tools/set_default_font.py')
replacements={}
with zipfile.ZipFile(candidate) as z:
 helper['set_calculation_defaults'](z,replacements)
 parts=[(item,z.read(item.filename)) for item in z.infolist()]
with zipfile.ZipFile(candidate,'w',zipfile.ZIP_DEFLATED) as z:
 for item,data in parts:z.writestr(item,replacements.get(item.filename,data))

w0=openpyxl.load_workbook(root/'Variables_dtype_before.xlsx')
w1=openpyxl.load_workbook(candidate)
expected={f"K{e['row']}":e['formula'] for e in spec['entries']}
assert w0.sheetnames==w1.sheetnames
for a,b in zip(w0,w1):
 assert (a.max_row,a.max_column)==(b.max_row,b.max_column)
 for row in a:
  for cell in row:
   target=b[cell.coordinate]
   if a.title=='Variables' and cell.coordinate in expected:
    assert target.value==expected[cell.coordinate] and target.data_type=='s'
    assert target.alignment.wrap_text and target.alignment.vertical=='top'
    for prop in ['font','fill','border','protection']:
     assert copy.copy(getattr(cell,prop))==copy.copy(getattr(target,prop))
   else:
    assert cell.value==target.value and cell._style==target._style
assert w1.calculation.calcMode=='autoNoTable'
assert w1.calculation.iterateCount==100 and w1.calculation.iterateDelta==0.001

with zipfile.ZipFile(root/'Variables_dtype_before.xlsx') as a,zipfile.ZipFile(candidate) as b:
 assert a.namelist()==b.namelist()
 for name in a.namelist():
  if name not in ['xl/styles.xml','xl/worksheets/sheet1.xml','xl/workbook.xml']:
   assert a.read(name)==b.read(name),name
with zipfile.ZipFile(candidate) as z,zipfile.ZipFile(root/'final_import_compatible.xlsx','w',zipfile.ZIP_DEFLATED) as out:
 for item in z.infolist():
  data=z.read(item.filename)
  if item.filename=='xl/theme/theme1.xml':
   data=data.replace(b'val="windowText"',b'val="windowText" lastClr="000000"').replace(b'val="window"',b'val="window" lastClr="FFFFFF"')
  out.writestr(item,data)

report=json.loads((root/'VERIFICATION.json').read_text(encoding='utf-8'))
report['updated_sha256']=hashlib.sha256(candidate.read_bytes()).hexdigest()
report['calculation_settings']='autoNoTable; iterateCount=100; iterateDelta=0.001; no live formulas introduced'
report['saved_workbook_typed_checks_passed']=True
(root/'VERIFICATION.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
if '--install' in __import__('sys').argv:
 # Replace atomically only after the externally-rendered candidate was reviewed.
 temporary=source.with_name('Variables_dtype.formulas.tmp.xlsx')
 temporary.write_bytes(candidate.read_bytes())
 assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['source_sha256']
 os.replace(temporary,source)
 assert source.read_bytes()==candidate.read_bytes()
 print('Installed 38 checked formula specifications into '+str(source))
else:
 print('Final candidate checks passed; ready for visual review')
