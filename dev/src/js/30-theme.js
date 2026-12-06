/* i18n and theme */
try{const th=localStorage.getItem('pc2t');if(th)document.documentElement.dataset.theme=th}catch(e){}
function curTheme(){return document.documentElement.dataset.theme||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')}