const hre=require("hardhat");
const fs=require("node:fs");
const {verifyManifest}=require("./manifest");
async function main(){
 const network=await hre.ethers.provider.getNetwork();
 const id=Number(network.chainId);
 if(![31337,84532,8453].includes(id))throw Error("Unsupported chain");
 if(!process.env.MINT_MANIFEST)throw Error("Set MINT_MANIFEST to a validated manifest path");
 const m=verifyManifest(JSON.parse(fs.readFileSync(process.env.MINT_MANIFEST,"utf8")));
 if(id===8453&&(m.provenance.status!=="reviewed"||process.env.CONFIRM_BASE_MAINNET!=="YES"))throw Error("Base mainnet requires reviewed provenance and explicit CONFIRM_BASE_MAINNET=YES");
 if(id!==31337&&!process.env.PRIVATE_KEY)throw Error("Configure a fresh funded signer locally; never commit a key");
 const [signer]=await hre.ethers.getSigners(); if(!signer)throw Error("No signer");
 const factory=await hre.ethers.getContractFactory("ProofOfFish");
 const tx=await factory.getDeployTransaction(m.datasetRoot,m.datasetDigest);
 console.log("Chain:",id,"dataset:",m.datasetDigest,"deployer:",signer.address);
 console.log("Estimated deploy gas:",String(await hre.ethers.provider.estimateGas({...tx,from:signer.address})));
 const c=await factory.deploy(m.datasetRoot,m.datasetDigest);
 await c.waitForDeployment();let receipt=await c.deploymentTransaction().wait();
 if(await c.datasetRoot()!==m.datasetRoot||await c.datasetDigest()!==m.datasetDigest)throw Error("Deployment commitment mismatch");
 const config={chainId:id,address:await c.getAddress(),datasetRoot:m.datasetRoot,datasetDigest:m.datasetDigest,txHash:receipt.hash,blockNumber:receipt.blockNumber,manifestPath:"data/mint-manifest.json"};
 console.log(JSON.stringify(config,null,2));
 if(process.env.DEPLOYMENT_OUTPUT)fs.writeFileSync(process.env.DEPLOYMENT_OUTPUT,JSON.stringify(config,null,2)+"\n",{flag:"wx"});
}
main().catch(e=>{console.error(e.message);process.exitCode=1;});
