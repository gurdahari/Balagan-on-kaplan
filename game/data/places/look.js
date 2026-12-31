// Fronts of real places, see docs/orders/real.md and world/places.js
export default {
  // "more of a stand than a restaurant … outdoor seating on a busy street, limited tables packed closely together"; one orders at the window towards the covered street; group "We Like You Too" (text only, no picture yet)
  gdb:{ he:['GDB'], en:['GDB', 'GDB Burger'], src:['https://www.atly.com/location/GDB.md', 'https://wolt.com/en/isr/tel-aviv'], seen:'2026-12-31', sure:'text', w:6.4,
    skin:['paint', '#17181a'], base:['#0f1011', .16],
    open:[ { t:'hatch', x:-.75, w:3.5, y:1.0, h:1.5, frame:'#0c0c0c', bar:['steel', .38] }, { t:'door', x:2.2, w:.95, h:2.3, frame:'#0c0c0c', leaf:'glass' } ],
    sign:{ t:'painted', x:0, y:2.72, w:5.9, h:.5, board:'#17181a', ink:'#ffffff', logo:'gdb', text:'GDB' },
    lamps:[ ['tube', -.75, 2.6, 2.6] ],
    out:[ ['table', -2.4, 1.7, 0, '#2a211b'], ['chair', -3.0, 1.7, 90], ['chair', -1.8, 1.7, -90], ['table', -.7, 1.7, 0, '#2a211b'], ['chair', -1.3, 1.7, 90], ['chair', -.1, 1.7, -90], ['table', -2.4, 3.3, 0, '#2a211b'], ['chair', -3.0, 3.3, 90], ['chair', -1.8, 3.3, -90], ['table', -.7, 3.3, 0, '#2a211b'], ['chair', -1.3, 3.3, 90], ['chair', -.1, 3.3, -90] ],
    in:{ floor:['tile', '#55585a'], wall:'#1c1d1f', counter:'steel', light:'warm', what:['open kitchen', 'steel counter'] } }
};
