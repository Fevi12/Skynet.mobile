// Skynet for Bangle.js — klar til åpen klokke
var ordtak = ["Sun Tzu: Kjenn deg selv og situasjonen.","Aurelius: Kontroller det som er ditt.","Friedman: Se insentivene."];
function vis(){ g.clear(); g.setFont("Vector",28); g.drawString("SKYNET",10,20); g.setFont("Vector",16); g.drawString(ordtak[Math.floor(Math.random()*ordtak.length)],10,70,180); }
Bangle.on('lcdPower',function(on){ if(on) vis(); });
setWatch(vis, BTN1, {repeat:true, edge:"falling"});
vis();
