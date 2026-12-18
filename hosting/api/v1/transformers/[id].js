const snapshot=require('../../../snapshot.json');
module.exports=(req,res)=>{
  const asset=snapshot.ranking.find(row=>row.asset_id===req.query.id);
  return asset?res.status(200).json({dataMode:'synthetic',asset,
    interpretation:'Relative inspection priority. Failure probability is unavailable.'})
    :res.status(404).json({error:'Unknown transformer'});
};
