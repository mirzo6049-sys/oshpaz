/* districts, time */
const CITIES=['Душанбе','Худжанд','Бохтар','Куляб','Истаравшан','Пенджикент','Турсунзаде','Вахдат','Гиссар','Нурек','Исфара','Канибадам','Хорог'];
const cityOf=c=>c.city||CITIES[0];
function areas(c){return cityOf(c)!==CITIES[0]?[cityOf(c)]:c.areas&&c.areas.length?c.areas:DISTR}
function fixTime(){const c=B.c,w=sch(c,B.date);if(!w.on)return;let hh=parseInt(B.time);if(B.date===today)hh=Math.max(hh,hourNow()+1);const mx=Math.max(w.s,w.e-B.hrs);hh=Math.min(Math.max(hh,w.s),mx);B.time=hh+':00'}
function timeOpts(c,date,hrs,time){const w=sch(c,date);let a=9,b=20;if(w.on){a=w.s;b=Math.max(w.s,w.e-hrs)}if(date===today)a=Math.max(a,hourNow()+1);let o='';for(let h=a;h<=b;h++)o+=`<option ${time===h+':00'?'selected':''}>${h}:00</option>`;return o||`<option>${time}</option>`}
