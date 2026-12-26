const paths={
 compass:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM16 8l-2 6-6 2 2-6z',
 user:'M16 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0ZM4 21v-1a6 6 0 0 1 6-6h4a6 6 0 0 1 6 6v1',
 search:'M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0ZM16 16l6 6',
 heart:'M20.5 5.5a5.5 5.5 0 0 0-7.8 0L12 6l-.7-.5a5.5 5.5 0 0 0-7.8 7.8L12 21l8.5-7.7a5.5 5.5 0 0 0 0-7.8Z',
 stats:'M5 20v-6m7 6V4m7 16V9',
 play:'M6 3v18l15-9z',bolt:'M13 2 4 14h7l-1 8L21 9h-8z',
 shuffle:'M3 6h2c6 0 7 12 13 12h3m-3-3 3 3-3 3M3 18h2c2 0 3-1 5-3m4-6c1-2 3-3 5-3h2m-3-3 3 3-3 3',
 sliders:'M3 7h4m4 0h10M3 17h10m4 0h4M11 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0Zm6 10a2 2 0 1 1-4 0 2 2 0 1 1 4 0Z',
 monitor:'M2 4h20v13H2zM12 17v4m-4 0h8',
 phone:'M7 2h10a1 1 0 0 1 1 1v18a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1V3a1 1 0 0 1 1-1ZM11 19h2',
 close:'M5 5l14 14M19 5 5 19',back:'M20 12H4m7-7-7 7 7 7',
 full:'M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6',
 fit:'M9 3v6H3m18 0h-6V3M3 15h6v6m6 0v-6h6',
 share:'M10 14 21 3m-9 0h9v9M8 6H5a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2v-3',
 star:'M12 2l3 6.4 7 .9-5 5 1.2 7L12 18l-6.2 3.3L7 14.3l-5-5 7-.9z',
 like:'M7 21H3V10h4zm0-10 5-9c4 0 2 6 2 7h5q3 0 2 4l-2 7q0 1-2 1H7z',
 online:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM2 12h20M12 2Q3 12 12 22Q21 12 12 2Z',
 grid:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
 pad:'M8 6h8q4 0 5 5l1 6q0 5-6-1H8q-6 6-6 1l1-6q1-5 5-5ZM6 11h4m-2-2v4m7-1h.1m2-2h.1'
};
export const icon=name=>'<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" stroke="currentColor" stroke-width="'+(name==='stats'?3:1.9)+'" stroke-linecap="round" stroke-linejoin="round" fill="'+(['play','bolt'].includes(name)?'currentColor':'none')+'"><path d="'+paths[name]+'"/></svg>';
