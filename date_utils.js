function parseJourneyDate(value){
 if(value instanceof Date&&!isNaN(value))return {date:[value.getFullYear(),String(value.getMonth()+1).padStart(2,'0'),String(value.getDate()).padStart(2,'0')].join('-'),datePrecision:'day'};
 const text=String(value??'').trim().replace(/-+$/,'');
 if(!/^\d{4}(-\d{2}){0,2}$/.test(text))throw Error('Netinkama data: '+text);
 const [year,month,day]=text.split('-').map(Number);
 if(year<1000||year>9999||(month!==undefined&&(month<1||month>12)))throw Error('Netinkama data: '+text);
 if(day!==undefined){const check=new Date(year,month-1,day);if(check.getFullYear()!==year||check.getMonth()!==month-1||check.getDate()!==day)throw Error('Netinkama data: '+text)}
 return {date:text,datePrecision:day!==undefined?'day':month!==undefined?'month':'year'};
}
function displayJourneyDate(t){if(t.datePrecision==='year'||t.date.length===4)return t.date+' (mėnuo ir diena nenurodyti)';if(t.datePrecision==='month'||t.date.length===7)return t.date+' (diena nenurodyta)';return t.date}
