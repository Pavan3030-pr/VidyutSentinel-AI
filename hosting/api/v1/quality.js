const snapshot=require('../../snapshot.json');
module.exports=(req,res)=>{
  if(req.method && req.method!=='GET'){res.setHeader('Allow','GET');return res.status(405).json({error:'Method not allowed'});}
  return res.status(200).json({
  dataMode:'synthetic',total:snapshot.candidate_count,
  observed:snapshot.candidate_count-snapshot.unknown,needsData:snapshot.unknown,
  reviewQueue:snapshot.ranking.filter(a=>a.hybrid_score===null).map(a=>a.asset_id),
  modelStatus:snapshot.model_status,fieldValidated:false
});
};
