// Side jobs that can be repeated; the engine treats them like missions with changing places. `make` builds the steps when the job begins, `go` = starts from the phone.
export const JOBS = [
  { id:'shift', job:true, go:true, after:'door', cars:1, title:{ he:'משמרת Wolt', en:'Wolt Shift' }, sub:{ he:'הזמנות, קומות, כוכבים. מתי שרוצים', en:'Orders, floors, stars. Whenever you like' }, how:{ he:'האפליקציה הכחולה בטלפון', en:'The blue application in the phone' }, unit:{ he:'משלוחים ברצף', en:'deliveries in one go' }, star:0,
    score:m => m.F.n || 0, make:() => ({ steps:[{ k:'offer' }] }), rest:m => { const n = m.F.n || 0; m.rows.push(['m_rides', String(n)], ['m_stars', n ? (m.F.sum/n).toFixed(1)+' ★' : '–'], ['m_earned', '₪'+(m.F.cash || 0)]); } },
];
