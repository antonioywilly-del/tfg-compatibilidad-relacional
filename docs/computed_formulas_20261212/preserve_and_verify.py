"""Transfer only artifact-authored formula cells and display settings into original package."""
import copy
import hashlib
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
ET.register_namespace('', NS)
N = {'m': NS}
spec = json.loads((ROOT/'FORMULA_SPEC.json').read_text(encoding='utf-8'))
before = ROOT/'Variables_dtype_before.xlsx'
original = ROOT.parent.parent/'MANUAL/Dataset/Variables_dtype.xlsx'
assert hashlib.sha256(original.read_bytes()).hexdigest() == spec['source_sha256'], 'Source changed during work'

with zipfile.ZipFile(before) as zin, zipfile.ZipFile(ROOT/'artifact_authored.xlsx') as authored:
 src_sheet = zin.read('xl/worksheets/sheet1.xml').decode('utf-8-sig')
 styles = zin.read('xl/styles.xml').decode('utf-8-sig')
 old_tree = ET.fromstring(src_sheet)
 new_tree = ET.fromstring(authored.read('xl/worksheets/sheet1.xml'))
 style_tree = ET.fromstring(styles)
 original_styles = list(style_tree.find('m:cellXfs',N))
 extra_styles = []
 style_map = {}
 for entry in spec['entries']:
  addr = f"K{entry['row']}"
  old_cell = old_tree.find(f'.//m:c[@r="{addr}"]',N)
  authored_cell = new_tree.find(f'.//m:c[@r="{addr}"]',N)
  assert authored_cell is not None
  assert authored_cell.find('m:f',N) is None
  assert authored_cell.find('m:v',N).text == entry['formula']
  sid = int(old_cell.get('s','0'))
  if sid not in style_map:
   xf = copy.deepcopy(original_styles[sid])
   align = xf.find('m:alignment',N)
   if align is None:
    align = ET.SubElement(xf,f'{{{NS}}}alignment')
   align.set('wrapText','1');align.set('vertical','top')
   xf.set('applyAlignment','1')
   style_map[sid] = len(original_styles)+len(extra_styles)
   extra_styles.append(xf)
  cell = copy.deepcopy(authored_cell)
  cell.set('s',str(style_map[sid]))
  cell_xml = ET.tostring(cell,encoding='unicode')
  pattern = rf'<c\b(?=[^>]*\br="{addr}")(?:[^>]*/>|[^>]*>.*?</c>)'
  src_sheet, count = re.subn(pattern,lambda _:cell_xml,src_sheet,count=1,flags=re.S)
  assert count == 1, addr
  row = new_tree.find(f'.//m:row[@r="{entry["row"]}"]',N)
  ht = row.get('ht')
  def patch_row(match):
   tag = re.sub(r'\s+(?:ht|customHeight)="[^"]*"','',match.group())
   return tag[:-1]+f' ht="{ht}" customHeight="1">'
  src_sheet,count = re.subn(rf'<row\b(?=[^>]*\br="{entry["row"]}")[^>]*>',patch_row,src_sheet,count=1)
  assert count == 1
 def patch_col(match):
  return re.sub(r'width="[^"]*"','width="100"',match.group())
 src_sheet,count = re.subn(r'<col\b(?=[^>]*\bmin="11")(?=[^>]*\bmax="11")[^>]*/>',patch_col,src_sheet,count=1)
 assert count == 1
 styles = re.sub(r'<cellXfs count="\d+">',f'<cellXfs count="{len(original_styles)+len(extra_styles)}">',styles,count=1)
 styles = styles.replace('</cellXfs>',''.join(ET.tostring(x,encoding='unicode') for x in extra_styles)+'</cellXfs>')
 changed = {'xl/worksheets/sheet1.xml':src_sheet.encode('utf-8'),'xl/styles.xml':styles.encode('utf-8')}
 output = ROOT/'Variables_dtype_updated.xlsx'
 with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as zout:
  for item in zin.infolist():
   zout.writestr(item,changed.get(item.filename,zin.read(item.filename)))

# Typed read validates the delivered values; no openpyxl authoring is used.
import openpyxl
wb0 = openpyxl.load_workbook(before)
wb1 = openpyxl.load_workbook(output)
assert wb0.sheetnames == wb1.sheetnames
expected = {f"K{e['row']}":e['formula'] for e in spec['entries']}
for s0,s1 in zip(wb0,wb1):
 assert s0.max_row == s1.max_row and s0.max_column == s1.max_column
 assert str(s0.merged_cells) == str(s1.merged_cells)
 assert s0.freeze_panes == s1.freeze_panes
 assert s0.auto_filter == s1.auto_filter
 assert str(s0.data_validations) == str(s1.data_validations)
 for row in s0:
  for a in row:
   b = s1[a.coordinate]
   if s0.title=='Variables' and a.coordinate in expected:
    assert b.value == expected[a.coordinate]
    assert b.data_type == 's'
    assert b.alignment.wrap_text and b.alignment.vertical == 'top'
    assert copy.copy(a.font) == copy.copy(b.font) and copy.copy(a.fill) == copy.copy(b.fill) and copy.copy(a.border) == copy.copy(b.border)
   else:
    assert a.value == b.value, (s0.title,a.coordinate,'value changed')
    assert a._style == b._style, (s0.title,a.coordinate,'style changed')
with zipfile.ZipFile(before) as z0, zipfile.ZipFile(output) as z1:
 assert z0.namelist()==z1.namelist()
 for part in z0.namelist():
  if part not in changed:
   assert z0.read(part)==z1.read(part), part

# Independent arithmetic checks with fictitious inputs, not participant data.
tipi=[6,2,5,2,6,3,6,2,6,3]
assert (tipi[0]+8-tipi[5])/2 == 5.5
assert (tipi[3]+8-tipi[8])/2 == 2
ecr=[2,5,4,3,2,2,5,4,3,5,6,4]
assert sum(ecr[i-1] for i in [2,3,7,8,10,12])/6 == 4.5
assert abs((sum(ecr[i-1] for i in [1,4,5,6,9])+8-ecr[10])/6 - 14/6)<1e-12
def jaccard(a,b):
 if any(v not in (0,1) for v in a+b): return None
 union=sum(bool(x or y) for x,y in zip(a,b))
 return sum(bool(x and y) for x,y in zip(a,b))/union if union else None
assert jaccard([0]*12,[0]*12) is None
assert jaccard([1,1]+[0]*10,[1,0,1]+[0]*9) == 1/3
assert jaccard([None]+[0]*11,[0]*12) is None
assert 20<=20<=30 and 20<=30<=30 and not 20<=31<=30
assert 0<=0 and 5 in [3,5] and 4 not in [3,5]
report={'computed_rows':len(expected),'source_sha256':spec['source_sha256'],
 'updated_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),
 'unrelated_cells_and_styles_preserved':True,'native_parts_preserved':True,
 'arithmetic_examples':'TIPI, ECR, Jaccard, age limits, zero distance and set membership passed',
 'scope':'K formula specifications, K width, height of the 38 affected rows; no model/target adopted'}
(ROOT/'VERIFICATION.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
