/* interface icons, one line weight for the whole app (category icons live in 05-catalog) */
const PIC={
 home:'<path d="M3.500 11 12 4l8.500 7"/><path d="M6 9.500V20h12V9.500M10 20v-5.500h4V20"/>',
 list:'<path d="M6 3.500h12v17l-3-2-3 2-3-2-3 2z"/><path d="M9.500 8.500h5M9.500 12.500h5"/>',
 cal:'<rect x="4" y="5.500" width="16" height="15" rx="3"/><path d="M4 10.500h16M8.500 3v4M15.500 3v4"/>',
 me:'<circle cx="12" cy="8.500" r="4"/><path d="M4.500 20.500c1-4 4-5.500 7.500-5.500s6.500 1.500 7.500 5.500"/>',
 pin:'<path d="M12 21.500c4.500-4.700 6.800-8.300 6.800-11.500a6.800 6.800 0 1 0-13.600 0c0 3.200 2.300 6.800 6.800 11.500z"/><circle cx="12" cy="10" r="2.500"/>',
 car:'<path d="M4 16.500v-4l2-5.500a2 2 0 0 1 1.900-1.300h8.200A2 2 0 0 1 18 7l2 5.500v4z"/><path d="M4.500 12h15M5.500 16.500V19h2.500v-2.500M16 16.500V19h2.500v-2.500M7.500 14.300h.01M16.500 14.300h.01"/>',
 ok:'<circle cx="12" cy="12" r="8.500"/><path d="m8.300 12.300 2.500 2.500 5-5.300"/>',
 x:'<path d="m6 6 12 12M18 6 6 18"/>',
 aim:'<circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="1.500" fill="currentColor"/><path d="M12 2.500V6M12 18v3.500M2.500 12H6M18 12h3.500"/>',
 eye:'<path d="M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12z"/><circle cx="12" cy="12" r="3"/>',
 stop:'<circle cx="12" cy="12" r="8.500"/><rect x="9" y="9" width="6" height="6" rx="1"/>',
 lock:'<rect x="5" y="10.500" width="14" height="10" rx="3"/><path d="M8 10.500V8a4 4 0 0 1 8 0v2.500"/>',
 sun:'<circle cx="12" cy="12" r="4"/><path d="M12 2.500v2M12 19.500v2M2.500 12h2M19.500 12h2M5.300 5.300l1.400 1.400M17.300 17.300l1.400 1.400M5.300 18.700l1.400-1.400M17.300 6.700l1.400-1.400"/>',
 moon:'<path d="M19.500 14.500A8 8 0 0 1 9.500 4.500a8 8 0 1 0 10 10z"/>',
 find:'<circle cx="11" cy="11" r="6.500"/><path d="m16 16 4.500 4.500"/>',
 heart:'<path d="M12 20s-7.500-4.500-7.500-10A4.200 4.200 0 0 1 12 7.500 4.200 4.200 0 0 1 19.500 10c0 5.500-7.500 10-7.500 10z"/>',
 star:'<path d="m12 3.500 2.600 5.400 5.900.8-4.300 4.100 1.100 5.900L12 16.800l-5.300 2.900 1.100-5.900L3.500 9.700l5.900-.8z" fill="currentColor" stroke="none"/>',
 people:'<circle cx="9" cy="8.500" r="3.500"/><path d="M2.500 19.500c.7-3.500 3.200-5 6.500-5s5.800 1.500 6.500 5M15.500 5.300a3.500 3.500 0 0 1 0 6.400M18 14.800c2 .7 3.100 2.200 3.500 4.700"/>',
 time:'<circle cx="12" cy="12" r="8.500"/><path d="M12 7v5.300l3.300 2"/>',
 left:'<path d="m14.500 5.500-6.500 6.500 6.500 6.500"/>',right:'<path d="m9.500 5.500 6.500 6.500-6.500 6.500"/>',send:'<path d="M4 12h15M13 6l6 6-6 6"/>'};
const pic=(k,s)=>`<svg class="pc" width="${s||22}" height="${s||22}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${PIC[k]||''}</svg>`;
