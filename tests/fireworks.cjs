const assert = require('node:assert/strict');
const vm = require('node:vm');
const html = require('node:fs').readFileSync('verification/fireworks.html', 'utf8');
const nodes = Object.fromEntries([...html.matchAll(/id="([^"]+)"/g)]
  .map(([,id]) => [id, {selectedIndex:0, style:{}}]));
const document = {getElementById:id => nodes[id]};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0], {document});
assert.match(nodes.result.innerHTML, /citation/);
for (let v=0; v<3; v++) {
  nodes.version.selectedIndex = v;
  nodes.version.onchange();
  for (let p=0; p<4; p++) {
    nodes.proposal.selectedIndex = p;
    nodes.proposal.onchange();
    for (let t=0; t<3; t++) {
      nodes.clock.selectedIndex = t;
      nodes.clock.onchange();
      const ok = v===0 && p===1 && t===0;
      assert.equal(nodes.result.className, ok ? 'pass' : '');
      assert.match(nodes.result.innerHTML, ok ? /Release/ : /Hold/);
      assert.equal(nodes.count.textContent, p<2 ? '3 / 4' : '2 / 4');
      assert.equal(nodes.total.textContent, ok ? '3 / 4' : '2 / 4');
      assert.equal(nodes.match.style.width, p<2 ? '75%' : '50%');
      assert.equal(nodes.release.style.width, ok ? '75%' : '50%');
      if (v) assert.match(nodes.result.innerHTML, /unconfirmed/);
      if (t) assert.match(nodes.result.innerHTML, t===1 ? /deadline/ : /Missing/);
      if (p===3) assert.match(nodes.result.innerHTML, /abstained/);
    }
  }
}
console.log('36 synthetic decisions passed');
