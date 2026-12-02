import json,sys,re
from pathlib import Path
from datetime import datetime,date
import openpyxl
ROOT=Path(__file__).resolve().parent
SOURCE=Path(sys.argv[1]) if len(sys.argv)>1 else Path(r'C:\Users\audkaba\OneDrive - Kaunas University of Technology\konferencijos\kelioniu sarasas.xlsx')
GROUPS=[(0,'flight'),(4,'train'),(8,'bus'),(12,'ferry'),(16,'car')]
def parse_date(value):
 if isinstance(value,(datetime,date)):return value.date().isoformat() if isinstance(value,datetime) else value.isoformat(),'day'
 text=str(value).strip().rstrip('-')
 if re.fullmatch(r'\d{4}',text) and 1000<=int(text)<=9999:return text,'year'
 if re.fullmatch(r'\d{4}-\d{2}',text):datetime.strptime(text,'%Y-%m');return text,'month'
 if re.fullmatch(r'\d{4}-\d{2}-\d{2}',text):datetime.strptime(text,'%Y-%m-%d');return text,'day'
 raise ValueError(f'Unsupported date: {value!r}')
def export():
 sheet=openpyxl.load_workbook(SOURCE,data_only=True).worksheets[0];trips=[]
 city_text=(ROOT/'cities.js').read_text(encoding='utf-8-sig');places=json.loads(city_text.split('const places = ',1)[1].split(';',1)[0]);aliases={alias.lower():r[0] for r in places for alias in [r[0],*r[3:]]}
 rules=json.loads((ROOT/'trip_rules.js').read_text(encoding='utf-8-sig').split('window.TRIP_RULES = ',1)[1].split(';',1)[0])['typeOverrides']
 for rowno,row in enumerate(sheet.iter_rows(min_row=3,values_only=True),3):
  for col,kind in GROUPS:
   if col>=len(row):continue
   a,b,d=(*row[col:col+3],None,None,None)[:3]
   if a is None and b is None and d is None:continue
   if not a or not b or d is None:raise ValueError(f'Incomplete trip: row {rowno}, column {col+1}')
   try:date_text,precision=parse_date(d)
   except ValueError as e:raise ValueError(f'Row {rowno}, column {col+1}: {e}') from e
   origin,destination=str(a).strip(),str(b).strip();ca,cb=aliases.get(origin.lower(),origin),aliases.get(destination.lower(),destination)
   output_type=kind
   for rule in rules:
    if rule['sourceType']==kind and ((rule['from'],rule['to'])==(ca,cb) or rule.get('bidirectional') and (rule['from'],rule['to'])==(cb,ca)):
     output_type=rule['type'];break
   trip=dict(origin=origin,destination=destination,date=date_text,datePrecision=precision,type=output_type)
   if kind!=output_type:trip['sourceType']=kind
   trips.append(trip)
 (ROOT/'data.js').write_text('window.TRIPS = '+json.dumps(trips,ensure_ascii=False)+';\n',encoding='utf-8')
 from collections import Counter
 print(f'Exported {len(trips)} trips. Types: {dict(Counter(t["type"] for t in trips))}. Date precision: {dict(Counter(t["datePrecision"] for t in trips))}')
if __name__=='__main__':export()
