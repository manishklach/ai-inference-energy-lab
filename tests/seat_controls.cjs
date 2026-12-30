// Run the actual offline view and verify all operator-visible choices.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const page=fs.readFileSync(__dirname+'/../verification/seat_controls.html','utf8');
assert.ok(page.includes("default-src 'none'"));
const dom={};
vm.runInNewContext(page.split('<script>')[1].split('</script>')[0],
 {document:{getElementById:id=>dom[id]??={}}});
const layouts=new Set();
for(let s=0;s<2;s++){
 for(let j=0;j<6;j++){
  for(let i=0;i<6;i++){
   const cards=dom.tickets.innerHTML;
   layouts.add(cards);
   const rows=[...cards.matchAll(/PASS ([XYZ])<\/small><strong>(\w+)<\/strong><span>(\w+)/g)];
   assert.equal(new Set(rows.map(r=>r[1])).size,3);
   assert.equal(new Set(rows.map(r=>r[2])).size,3);
   const key=s?'F2':'D7';
   assert.equal(rows.find(r=>r[3]==='Current')[2],key);
   const expected=[rows[0][2],rows.find(r=>r[1]==='X')[2],key];
   const answers=[...dom.strategies.innerHTML.matchAll(/>(\w+) · (correct|wrong)</g)];
   assert.deepEqual(answers.map(r=>r[1]),expected);
   assert.deepEqual(answers.map(r=>r[2]),expected.map(x=>x===key?'correct':'wrong'));
   assert.deepEqual(dom.strategies.innerHTML.match(/\d+ \/ 72/g),['24 / 72','24 / 72','72 / 72']);
   dom.move.onclick();
  }
  dom.name.onclick();
 }
 dom.swap.onclick();
}
assert.equal(layouts.size,72);
dom.swap.onclick();dom.name.onclick();dom.move.onclick();dom.reset.onclick();
assert.match(dom.now.textContent,/Order 1\/6 · Labels 1\/6 · Booking 1\/2/);
console.log('PASS 72 layouts, 216 choices and reset');
