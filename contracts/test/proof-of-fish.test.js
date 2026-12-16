const {expect}=require("chai");
const {ethers}=require("hardhat");
const {buildManifest,verifyManifest,normalizeLake,leaf}=require("../scripts/manifest");
const input={schema:"mlc-reviewed-lakes-v1",provenance:{status:"fixture",sources:[{path:"fixture:synthetic-test-rows",sha256:"a".repeat(64)}],review:"Synthetic adversarial tests only; no DNR claim."},lakes:[
 {mapId:"01234500",name:"Test Lake & \"<North>\"",county:"Test County",species:["Yellow perch","Bluegill"],firstSurveyDate:"2001-01-08",lastSurveyDate:"2024-09-17"},
 {mapId:"12345600",name:"Test Lake B",county:"Test County",species:["Walleye"],firstSurveyDate:"2011-04-01",lastSurveyDate:"2020-02-29"},
 {mapId:"65432100",name:"Test Lake C",county:"Test County",species:["Northern pike"],firstSurveyDate:"2010-03-15",lastSurveyDate:"2020-06-01"}
]};
describe("ProofOfFish — immutable verified manifest",function(){
 let contract,m,alice,bob;
 beforeEach(async()=>{
  [alice,bob]=await ethers.getSigners();
  m=buildManifest(input);
  contract=await ethers.deployContract("ProofOfFish",[m.datasetRoot,m.datasetDigest]);
  await contract.waitForDeployment();
 });
 it("matches the deterministic JavaScript leaf computation and verifies each odd-tree entry",async()=>{
  expect(await contract.datasetRoot()).to.equal(m.datasetRoot);
  expect(await contract.datasetDigest()).to.equal(m.datasetDigest);
  for(const e of m.entries){expect(await contract.lakeLeaf(e.data)).to.equal(leaf(e.data));await contract.connect(bob).mint(e.data,e.proof);}
  expect(await contract.balanceOf(bob.address)).to.equal(3);
 });
 it("rejects arbitrary fake lake data, altered species, dates, name, county, count and swapped proof",async()=>{
  const e=m.entries[0];
  for(const patch of [{mapId:"99999900"},{name:"Invented"},{county:"False"},{speciesList:"Bluegill, Walleye"},{speciesCount:3},{firstSurveyDate:"2002-01-01"},{lastSurveyDate:"2023-01-01"}]){
   await expect(contract.mint({...e.data,...patch},e.proof)).to.be.revertedWith("ProofOfFish: invalid dataset proof");
  }
  await expect(contract.mint(e.data,m.entries[1].proof)).to.be.revertedWith("ProofOfFish: invalid dataset proof");
  await expect(contract.mint(e.data,[])).to.be.revertedWith("ProofOfFish: invalid dataset proof");
  expect(await contract.isMinted(e.data.mapId)).to.equal(false);
 });
 it("allows anyone to mint correct records but only once, and supports ERC721 transfer",async()=>{
  const e=m.entries[0],tid=BigInt(ethers.keccak256(ethers.toUtf8Bytes(e.data.mapId)));
  await expect(contract.connect(bob).mint(e.data,e.proof)).to.emit(contract,"LakeMinted");
  expect(await contract.ownerOf(tid)).to.equal(bob.address);
  expect(await contract.getMapId(tid)).to.equal(e.data.mapId);
  expect((await contract.getLakeData(tid)).name).to.equal(e.data.name);
  await expect(contract.connect(alice).mint(e.data,e.proof)).to.be.revertedWith("ProofOfFish: lake already minted");
  await contract.connect(bob).transferFrom(bob.address,alice.address,tid);
  expect(await contract.ownerOf(tid)).to.equal(alice.address);
  const meta=JSON.parse(Buffer.from((await contract.tokenURI(tid)).split(",")[1],"base64").toString());
  expect(meta.name).to.include(e.data.name);
  const svg=Buffer.from(meta.image.split(",")[1],"base64").toString();
  expect(svg).to.include("&amp;");
  expect(svg).to.include("&lt;North&gt;");
  expect(svg).not.to.include("<North>");
 });
 it("fails closed on malformed IDs, fields, zero commitments and out-of-order dates",async()=>{
  const e=m.entries[0];
  for (const invalid of ["1234500","abc12345","00000000"]){await expect(contract.mint({...e.data,mapId:invalid},e.proof)).to.be.reverted;}
  await expect(contract.mint({...e.data,name:""},e.proof)).to.be.reverted;
  await expect(contract.mint({...e.data,county:"bad\ntext"},e.proof)).to.be.reverted;
  await expect(contract.mint({...e.data,firstSurveyDate:"2025-01-01"},e.proof)).to.be.reverted;
  await expect(ethers.deployContract("ProofOfFish",[ethers.ZeroHash,m.datasetDigest])).to.be.revertedWith("ProofOfFish: empty dataset commitment");
 });
 it("manifest normalizes leading zero and rejects duplicate IDs, bad dates and tampered content",()=>{
  expect(normalizeLake({...input.lakes[0],mapId:"1234500"}).mapId).to.equal("01234500");
  expect(()=>buildManifest({...input,lakes:[input.lakes[0],{...input.lakes[0],mapId:"1234500"}]})).to.throw("Duplicate canonical map ID");
  expect(()=>normalizeLake({...input.lakes[0],lastSurveyDate:"2024-02-30"})).to.throw("Invalid date");
  expect(verifyManifest(m)).to.deep.equal(m);
  const tampered=JSON.parse(JSON.stringify(m));tampered.entries[0].data.name="fake";
  expect(()=>verifyManifest(tampered)).to.throw("Manifest content");
 });
 it("measures gas and token URI on an actual local EVM",async()=>{
  const e=m.entries[0];const receipt=await(await contract.mint(e.data,e.proof)).wait();const tid=BigInt(ethers.keccak256(ethers.toUtf8Bytes(e.data.mapId)));
  const uri=await contract.tokenURI(tid); console.log("fixture mint gas:",String(receipt.gasUsed),"tokenURI bytes:",Buffer.byteLength(uri));
  expect(receipt.gasUsed).to.be.lessThan(1_000_000n);
  expect(uri.startsWith("data:application/json;base64,")).to.equal(true);
 });
});
