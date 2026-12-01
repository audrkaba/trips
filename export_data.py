import json, sys
from pathlib import Path
from datetime import datetime
import openpyxl

ROOT = Path(__file__).resolve().parent
SOURCE = Path(sys.argv[1]) if len(sys.argv)>1 else Path(r'C:\Users\audkaba\OneDrive - Kaunas University of Technology\konferencijos\kelioniu sarasas.xlsx')
def export():
    sheet=openpyxl.load_workbook(SOURCE, data_only=True).active
    trips=[]
    for rowno,row in enumerate(sheet.iter_rows(min_row=3,values_only=True),3):
        for col,kind in [(0,'flight'),(4,'train'),(8,'bus'),(12,'ferry')]:
            a,b,d=row[col:col+3]
            if a is None and b is None and d is None: continue
            if not a or not b or not isinstance(d,datetime):
                raise ValueError(f'Nepilnas arba netinkamas įrašas: eilutė {rowno}, stulpelis {col+1}')
            trips.append(dict(origin=str(a).strip(),destination=str(b).strip(),date=d.date().isoformat(),type=kind))
    (ROOT/'data.js').write_text('window.TRIPS = '+json.dumps(trips,ensure_ascii=False)+';\n',encoding='utf-8')
    print(f'Eksportuota {len(trips)} atkarpų.')
if __name__=='__main__': export()
