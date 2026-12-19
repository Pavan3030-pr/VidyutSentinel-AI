const snapshot=require('../../snapshot.json');
module.exports=(req,res)=>{
  if(req.method && req.method!=='GET'){res.setHeader('Allow','GET');return res.status(405).json({error:'Method not allowed'});}
  const raw=req.query.budget??'20';
  if(typeof raw!=='string'||!/^\d+$/.test(raw)||Number(raw)<1||Number(raw)>snapshot.candidate_count)
    return res.status(400).json({error:'Invalid inspection budget'});
  const budget=Number(raw);
  const eligible=snapshot.ranking.filter(a=>a.hybrid_score!==null);
  const selected=eligible.slice(0,budget);
  return res.status(200).json({
    dataMode:'synthetic', budget, selected, unfilled:budget-selected.length,
    needsData:snapshot.unknown, aboveRatingSelected:selected.filter(a=>a.loading_score>1).length,
    tieAtBoundary:budget<eligible.length&&eligible[budget-1].hybrid_score===eligible[budget].hybrid_score
  });
};
