const snapshot=require('../../snapshot.json');
module.exports=(req,res)=>{
  if(req.method && req.method!=='GET'){res.setHeader('Allow','GET');return res.status(405).json({error:'Method not allowed'});}
  res.setHeader('Cache-Control','public, max-age=0, s-maxage=120');
  return res.status(200).json(snapshot);
};
