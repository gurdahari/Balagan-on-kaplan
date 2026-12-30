// first rows until the table of tools/map/brands.tsv is there
const b = (he, en, sign, board, ink, word, logo, o = {}) => ({ he, en, sign, board, ink, word, logo, ...o });
export const BRANDS = { real:true, list:{
  mcdonalds:b("מקדונלד'ס", "McDonald's", 'letters', '#b71c1c', '#ffffff', "McDonald's", 'mcdonalds', { blade:1, frame:'#2b2b2b' }), superpharm:b('סופר-פארם', 'Super-Pharm', 'box', '#ffffff', '#1f3f94', 'סופר-פארם', 'superpharm', { blade:1, frame:'#e8e8e8' }),
  aroma:b('ארומה', 'Aroma', 'box', '#141414', '#ffffff', 'ארומה', 'aroma', { blade:1, frame:'#1b1b1b' }), ricochet:b('ריקושט', 'Ricochet', 'box', '#1d1d1f', '#c6d92f', 'ריקושט', 'ricochet', { frame:'#1b1b1b' }), gdb:b('', 'GDB', 'neon', '#141414', '#ffffff', 'GDB', 'gdb', { frame:'#1b1b1b', font:'secular' })
}, of(he, en) { const s = (he+' '+en).toLowerCase(); for (const id in this.list) { const q = this.list[id]; if ((q.he && s.includes(q.he)) || (q.en && s.includes(q.en.toLowerCase()))) return id; } return null; } };
