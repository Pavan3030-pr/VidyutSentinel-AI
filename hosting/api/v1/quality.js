const snapshot=require('../../snapshot.json');
module.exports=(req,res)=>res.status(200).json({
  dataMode:'synthetic',total:snapshot.candidate_count,
  observed:snapshot.candidate_count-snapshot.unknown,needsData:snapshot.unknown,
  reviewQueue:snapshot.ranking.filter(a=>a.hybrid_score===null).map(a=>a.asset_id),
  modelStatus:snapshot.model_status,fieldValidated:false
});
