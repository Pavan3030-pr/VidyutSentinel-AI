const snapshot=require('../../snapshot.json');
module.exports=(req,res)=>{
  res.setHeader('Cache-Control','public, max-age=0, s-maxage=120');
  return res.status(200).json(snapshot);
};
