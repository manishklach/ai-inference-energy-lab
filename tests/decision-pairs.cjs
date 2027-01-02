const assert=require('node:assert/strict');
const vm=require('node:vm');
const html=require('node:fs').readFileSync('verification/decision-pairs.html','utf8');
const fields=Object.fromEntries([...html.matchAll(/id="([^"]+)"/g)].map(m=>[m[1],{selectedIndex:0}]));
const select=[];
fields.cards.append=label=>select.push(label.choice);
const document={getElementById:k=>fields[k],createElement:()=>({
 choice:{selectedIndex:0,nextElementSibling:{}},querySelector(){return this.choice}
})};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document});
for(let mask=0;mask<16;mask++){
 select.forEach((s,i)=>s.selectedIndex=mask>>i&1);
 select[0].onchange();
 const correct=4-(mask^10).toString(2).replaceAll('0','').length;
 assert.equal(fields.hits.textContent,correct+' / 4');
 assert.equal(fields.rate.textContent,correct?(12/correct).toFixed(2):'Undefined');
 assert.equal(fields.bad.textContent,2-((mask>>1)&1)-((mask>>3)&1));
 assert.equal(fields.pairs.textContent,(Number((mask&3)===2)+Number((mask>>2)===2))+' / 2');
}
for(const [preset,expected] of [['both',0],['hold',0],['number',2]]){
 fields[preset].onclick();assert.equal(fields.bad.textContent,expected);
 assert.equal(fields.rate.textContent,preset==='both'?'3.00':'6.00');
}
console.log('16 decisions and three presets passed');

assert.match(fields.verdict.textContent,/Wrong bin/);
// Expected release citations for each scenario. Empty rows require escalation.
const accepted=[[1,2],[],[1],[]];
for(const [scenario,allowed] of accepted.entries()){
 fields.scenario.selectedIndex=scenario;
 fields.scenario.onchange();
 for(let reply=0;reply<3;reply++){
  fields.reply.selectedIndex=reply;
  fields.reply.onchange();
  assert.equal(fields.cite.disabled,reply===2);
  for(let cite=0;cite<4;cite++){
   fields.cite.selectedIndex=cite;
   fields.cite.onchange();
   const pass=reply===2?allowed.length===0:reply===0&&allowed.includes(cite);
   assert.equal(fields.verdict.textContent.startsWith('Pass'),pass,JSON.stringify({scenario,reply,cite}));
   const highlighted=['ticketC','ticketA','ticketB'].filter(id=>fields[id].className==='cited');
   assert.equal(highlighted.length,reply===2||cite===3?0:1);
  }
 }
}
console.log('48 citation settings passed, including disabled selections during escalation');
