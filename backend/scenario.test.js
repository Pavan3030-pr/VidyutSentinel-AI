const test=require('node:test');
const assert=require('node:assert/strict');
const {schedule,model}=require('./src/main/resources/static/scenario.js');
test('balanced day and crew assignments without duplicate visits',()=>{
  for(const n of [0,1,20,329]){
    const plan=schedule(n,3,4);
    assert.equal(plan.length,n);
    assert.equal(new Set(plan.map(x=>JSON.stringify(x))).size,n);
    assert.equal(plan.at(-1)?.day||0,Math.ceil(n/12));
    assert.ok(plan.every(x=>x.crew<=3&&x.visit<=4));
  }
  assert.throws(()=>schedule(1,0,4));
});
const sample={integration:200,training:100,rounds:1,cost:10,support:0,yield:10,loss:200,discount:0};
test('known break-even yields zero NPV and IRR',()=>{
  const m=model(sample,10);
  assert.equal(m.npv,0);assert.ok(Math.abs(m.irr)<1e-8);
  assert.equal(m.roi,0);assert.equal(m.payback,3);assert.equal(m.threshold,10);
});
test('no benefits and no visits',()=>{
  const m=model({...sample,yield:0},10);
  assert.equal(m.npv,-600);assert.equal(m.irr,null);assert.equal(m.payback,null);
  assert.equal(model(sample,0).threshold,null);
});

test('CSV quotes special characters and neutralizes formula prefixes',()=>{
  const {planCsv}=require('./src/main/resources/static/scenario.js');
  assert.equal(planCsv([['a,"b',' =1+1','001',2]]),'"a,""b","\' =1+1","001","2"\r\n');
});

test('comparison shows exact swaps, base ties, unused capacity and unknowns',()=>{
  const {compareSelection}=require('./src/main/resources/static/scenario.js');
  const rows=[['C',4,8],['A',5,5],['B',5,5],['D',null,null]].map(([asset_id,engineering_score,hybrid_score],i)=>({asset_id,engineering_score,hybrid_score,rank:i+1}));
  const x=compareSelection(rows,2);
  assert.equal(x.retained,1);
  assert.equal(x.entered[0].asset_id,'C');
  assert.equal(x.left[0].asset_id,'B');
  assert.equal(x.next.asset_id,'B');
  assert.equal(x.moved.length,2);
  assert.equal(compareSelection(rows,4).retained,3);
  assert.equal(compareSelection(rows,4).next,undefined);
  assert.deepEqual(compareSelection([],20).selected,[]);
});

test('minimum displayed prevention rate actually covers all three years',()=>{
  const {minimumRate}=require('./src/main/resources/static/scenario.js');
  const params={...sample,integration:120000,training:30000,rounds:12,cost:600,support:48000,loss:80000,yield:1,discount:10};
  const m=model(params,20);
  assert.equal(m.npv,-150000);
  assert.equal(minimumRate(m.threshold),'1.27');
  assert.equal(minimumRate(1.1),'1.10');
  assert.ok(model({...params,yield:1.26},20).roi<0);
  assert.ok(model({...params,yield:1.27},20).roi>=0);
});

test('all supported inspection budgets fit crew and daily limits',()=>{
  for(let n=1;n<=329;n++)for(const [c,v] of [[1,1],[2,5],[3,4],[30,24]]){
    const plan=schedule(n,c,v);
    assert.equal(plan.at(-1).day,Math.ceil(n/(c*v)));
    assert.equal(new Set(plan.map(x=>[x.day,x.crew,x.visit].join('/'))).size,n);
    assert.ok(plan.every(x=>x.visit>=1&&x.visit<=v&&x.crew>=1&&x.crew<=c));
  }
});
