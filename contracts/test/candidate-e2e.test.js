const {expect}=require("chai");
const {ethers}=require("hardhat");
const fs=require("node:fs");
const {verifyManifest}=require("../scripts/manifest");
const path=process.env.CANDIDATE_MANIFEST;
(path?describe:describe.skip)("Actual DNR candidate catalog integration",function(){
 it("deploys the complete manifest, mints distinct lakes and decodes the largest sample",async function(){
  this.timeout(60000);
  const m=verifyManifest(JSON.parse(fs.readFileSync(path,"utf8")));
  expect(m.provenance.status).to.equal("candidate");
  expect(m.entries.length).to.be.greaterThan(3000);
  const c=await ethers.deployContract("ProofOfFish",[m.datasetRoot,m.datasetDigest]);await c.waitForDeployment();
  const largest=m.entries.reduce((a,x)=>x.data.speciesList.length>a.data.speciesList.length?x:a);
  const sample=[m.entries[0],m.entries[Math.floor(m.entries.length/2)],m.entries.at(-1),largest];
  const ids=new Set();
  for(const e of sample){
   if(ids.has(e.data.mapId))continue;ids.add(e.data.mapId);
   const receipt=await(await c.mint(e.data,e.proof)).wait();
   const tokenId=BigInt(ethers.keccak256(ethers.toUtf8Bytes(e.data.mapId)));
   expect(await c.isMinted(e.data.mapId)).to.equal(true);
   const stored=await c.getLakeData(tokenId);expect(stored.speciesList).to.equal(e.data.speciesList);
   const metadata=JSON.parse(Buffer.from((await c.tokenURI(tokenId)).split(",")[1],"base64").toString());
   expect(metadata.name).to.include(e.data.name);
   console.log("actual candidate",e.data.mapId,e.data.name,"species",e.data.speciesCount,"gas",String(receipt.gasUsed));
  }
 });
});
