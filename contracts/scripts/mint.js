const hre=require("hardhat");
const fs=require("node:fs");
const {verifyManifest,normalizeMapId}=require("./manifest");
async function main(){
 const {MINT_MANIFEST,DEPLOYMENT_CONFIG,LAKE_MAP_ID}=process.env;
 if(!MINT_MANIFEST||!DEPLOYMENT_CONFIG||!LAKE_MAP_ID)throw Error("Set MINT_MANIFEST, DEPLOYMENT_CONFIG, LAKE_MAP_ID");
 const m=verifyManifest(JSON.parse(fs.readFileSync(MINT_MANIFEST,"utf8")));
 const config=JSON.parse(fs.readFileSync(DEPLOYMENT_CONFIG,"utf8"));
 if(config.chainId!==Number((await hre.ethers.provider.getNetwork()).chainId))throw Error("Wrong network");
 if(config.chainId===8453&&(m.provenance.status!=="reviewed"||process.env.CONFIRM_BASE_MAINNET!=="YES"))throw Error("Mainnet mint not confirmed");
 const [signer]=await hre.ethers.getSigners(); if(!signer)throw Error("No signer");
 const contract=await hre.ethers.getContractAt("ProofOfFish",config.address,signer);
 if(await contract.datasetRoot()!==m.datasetRoot||await contract.datasetDigest()!==m.datasetDigest)throw Error("Wrong dataset");
 const id=normalizeMapId(LAKE_MAP_ID);const entry=m.entries.find(x=>x.data.mapId===id); if(!entry)throw Error("Lake not in committed dataset");
 if(await contract.isMinted(id))throw Error("Already minted");
 const receipt=await(await contract.mint(entry.data,entry.proof)).wait();if(receipt.status!==1)throw Error("Mint failed");
 const tokenId=hre.ethers.keccak256(hre.ethers.toUtf8Bytes(id));
 console.log("Minted:",id,"token ID:",BigInt(tokenId).toString(),"transaction:",receipt.hash);
}
main().catch(e=>{console.error(e.message);process.exitCode=1;});
