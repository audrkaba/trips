"""Add reviewable normalized sheets without changing the original travel sheet."""
import argparse,json,hashlib
from pathlib import Path
from collections import Counter
from datetime import datetime
import openpyxl
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.worksheet.table import Table,TableStyleInfo
from openpyxl.utils import get_column_letter
from export_data import GROUPS,parse_date
ROOT=Path(__file__).resolve().parent
DERIVED=['Miestu_pavadinimai','Keliones_suvienodintos']
def load_json(name,prefix):return json.loads((ROOT/name).read_text(encoding='utf-8-sig').split(prefix,1)[1].split(';',1)[0])
def itinerary(kind,a,b,rail,road):
 rules=rail['overrides'] if kind=='train' else [r for r in road['overrides'] if r['type']==kind] if kind in ('bus','car') else []
 direct=next((r for r in rules if (r['from'],r['to'])==(a,b)),None)
 reverse=next((r for r in rules if (r['from'],r['to'])==(b,a)),None)
 via=direct.get('via',[]) if direct else reverse.get('via',[])[::-1] if reverse else []
 transfers=direct.get('transfers',[]) if direct else reverse.get('transfers',[])[::-1] if reverse else []
 return [a,*via,b],transfers

def decorate(sheet,widths,table_name):
 sheet.freeze_panes='A2';sheet.sheet_view.showGridLines=False
 for cell in sheet[1]:cell.font=Font(name='Calibri',size=11,bold=True,color='FFFFFF');cell.fill=PatternFill('solid',fgColor='183748');cell.alignment=Alignment(wrap_text=True,vertical='center')
 sheet.row_dimensions[1].height=36
 for i,width in enumerate(widths,1):sheet.column_dimensions[get_column_letter(i)].width=width
 for row in sheet.iter_rows(min_row=2):
  for cell in row:cell.alignment=Alignment(vertical='top',wrap_text=True)
 table=Table(displayName=table_name,ref=sheet.dimensions);table.tableStyleInfo=TableStyleInfo(name='TableStyleMedium2',showRowStripes=True);sheet.add_table(table)

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--input',required=True);parser.add_argument('--output',required=True);args=parser.parse_args()
 source=Path(args.input).resolve();output=Path(args.output).resolve()
 if source==output:raise ValueError('Stage to a separate file before replacing the source workbook.')
 wb=openpyxl.load_workbook(source);original=wb.worksheets[0]
 baseline=[(c.coordinate,c.value,c.number_format) for row in original for c in row]
 city_text=(ROOT/'cities.js').read_text(encoding='utf-8-sig');places=json.loads(city_text.split('const places = ',1)[1].split(';',1)[0]);aliases={alias.strip().lower():r for r in places for alias in [r[0],*r[3:]]}
 trips=load_json('data.js','window.TRIPS = ');rail=load_json('rail_config.js','window.RAIL_CONFIG = ');road=load_json('road_config.js','window.ROAD_CONFIG = ')
 for title in DERIVED:
  if title in wb:
   if wb[title]['A1'].value not in ('Originalus pavadinimas','Šaltinio lapas'):raise ValueError('Existing non-generated sheet: '+title)
   wb.remove(wb[title])
 city_sheet=wb.create_sheet(DERIVED[0]);city_sheet.append(['Originalus pavadinimas','Suvienodintas pavadinimas (EN)','Platuma','Ilguma','Panaudojimų skaičius','Pastaba'])
 normalized=wb.create_sheet(DERIVED[1]);normalized.append(['Šaltinio lapas','Eilutė','Transportas originale','Transportas suvienodintas','Iš – originalas','Į – originalas','Iš – suvienodinta (EN)','Į – suvienodinta (EN)','Data originale','Data suvienodinta','Datos tikslumas','Maršrutas su tarpiniais miestais','Persėdimai'])
 counts=Counter();trip_index=0;via_cities=set();kind_labels={'flight':'Skrydis','train':'Traukinys','bus':'Autobusas','ferry':'Laivas / keltas','car':'Automobilis'};precision_labels={'day':'Diena','month':'Mėnuo (diena nežinoma)','year':'Metai (mėnuo ir diena nežinomi)'}
 for rownum,row in enumerate(original.iter_rows(min_row=3,values_only=True),3):
  for col,kind in GROUPS:
   if col>=len(row):continue
   a,b,d=(*row[col:col+3],None,None,None)[:3]
   if a is None and b is None and d is None:continue
   t=trips[trip_index];trip_index+=1
   date_text,precision=parse_date(d)
   assert (str(a).strip(),str(b).strip(),date_text,kind)==(t['origin'],t['destination'],t['date'],t.get('sourceType',t['type'])),(rownum,col)
   ca,cb=aliases[str(a).strip().lower()][0],aliases[str(b).strip().lower()][0];sequence,transfers=itinerary(t['type'],ca,cb,rail,road);via_cities.update(sequence[1:-1]);counts[str(a)]+=1;counts[str(b)]+=1
   normalized.append([original.title,rownum,kind_labels[kind],kind_labels[t['type']],a,b,ca,cb,d,date_text,precision_labels[precision],' → '.join(sequence),', '.join(transfers)])
   normalized.cell(normalized.max_row,1).hyperlink=f"#'{original.title}'!{get_column_letter(col+1)}{rownum}"
   if isinstance(d,datetime):normalized.cell(normalized.max_row,9).number_format='yyyy-mm-dd'
 assert trip_index==len(trips)
 notes={'Mount Vesuvius':'Orientacinė autobusų atvykimo vieta prie lankytojų aikštelės, ne kraterio viršūnė.','Mount Etna':'Orientacinė autobusų atvykimo vieta prie Rifugio Sapienza.','Caminito del Rey':'Orientacinė lankytojų prieigos vieta; konkreti stotelė nepatikslinta.','Krka National Park':'Orientacinė lankytojų prieigos vieta; konkretus įėjimas nepatikslintas.','Plitvice Lakes National Park':'Orientacinė lankytojų prieigos vieta; konkretus įėjimas nepatikslintas.','Roslin':'Vartotojo patvirtinta: Rosvel = Roslin.','Bastei':'Vartotojo patvirtinta Saksonijos Alpių kelionės vieta.','Tisa':'Vartotojo patvirtinta: Tiso = Tisá.','Hallstatt':'Vartotojo patvirtinta: Halstad = Hallstatt.','Porto Garibaldi':'Vartotojo patvirtinta: Porta Garibaldi = Porto Garibaldi prie Comacchio.'}
 used=set()
 for raw,count in sorted(counts.items(),key=lambda item:(aliases[item[0].strip().lower()][0].casefold(),item[0].casefold(),item[0])):
  place=aliases[raw.strip().lower()];used.add(place[0]);city_sheet.append([raw,place[0],place[1],place[2],count,notes.get(place[0],'')])
 for name in sorted(via_cities-used):
  place=aliases[name.lower()];city_sheet.append([name,place[0],place[1],place[2],0,'Vartotojo nurodytas tarpinis maršruto miestas.'])
 decorate(city_sheet,[28,32,14,14,22,78],'CityNames');decorate(normalized,[19,10,23,25,26,26,30,30,21,20,36,95,28],'NormalizedTrips')
 city_sheet.sheet_properties.tabColor='049B86';normalized.sheet_properties.tabColor='2563EB';wb.active=0
 wb.save(output)
 check=openpyxl.load_workbook(output);assert [(c.coordinate,c.value,c.number_format) for row in check.worksheets[0] for c in row]==baseline,'Original sheet changed'
 assert check[DERIVED[1]].max_row==len(trips)+1
 report={'input':str(source),'output':str(output),'trip_count':len(trips),'mapping_rows':city_sheet.max_row-1,'original_sheet_preserved':True,'sha256':hashlib.sha256(output.read_bytes()).hexdigest()}
 output.with_suffix('.validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))
if __name__=='__main__':main()
