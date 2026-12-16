/* Proof of Fish v2: metadata comes from the committed manifest, never UI text. */
import Wallet from "./wallet.js";
const ABI=[
 "function datasetRoot() view returns (bytes32)",
 "function datasetDigest() view returns (bytes32)",
 "function isMinted(string mapId) view returns (bool)",
 "function ownerOf(uint256 tokenId) view returns (address)",
 "function tokenURI(uint256 tokenId) view returns (string)",
 "function mint((string mapId,string name,string county,string speciesList,uint256 speciesCount,string firstSurveyDate,string lastSurveyDate) data,bytes32[] proof)",
 "event LakeMinted(uint256 indexed tokenId,string indexed mapId,string name,string county,uint256 speciesCount)"
];
const RPC={8453:"https://mainnet.base.org",84532:"https://sepolia.base.org"};
const EXPLORER={8453:"https://basescan.org",84532:"https://sepolia.basescan.org"};
let configPromise,manifestPromise;
function normalizeMapId(value){let s=String(value??"");if(!/^\d{6,8}$/.test(s)||Number(s)===0)throw Error("Invalid DOW map ID");return s.padStart(8,"0");}
function computeTokenId(id){return BigInt(window.ethers.keccak256(window.ethers.toUtf8Bytes(normalizeMapId(id)))).toString();}
async function json(url){const r=await fetch(url);if(r.status===404)return null;if(!r.ok)throw Error("HTTP "+r.status);return r.json();}
async function config(){
 if(!configPromise)configPromise=(async()=>{
   const c=await json("./data/proof-of-fish-deployment.json"); if(!c)return null;
   if(!RPC[c.chainId]||!window.ethers.isAddress(c.address)||c.address===window.ethers.ZeroAddress||!window.ethers.isHexString(c.datasetRoot,32)||!window.ethers.isHexString(c.datasetDigest,32))throw Error("Invalid deployment configuration");
   return c;
 })().catch(e=>{configPromise=null;throw e;});
 return configPromise;
}
async function readContract(c){
 const provider=new window.ethers.JsonRpcProvider(RPC[c.chainId]);
 if(Number((await provider.getNetwork()).chainId)!==c.chainId)throw Error("Wrong read network");
 if(await provider.getCode(c.address)==="0x")throw Error("No contract deployed at configured address");
 const contract=new window.ethers.Contract(c.address,ABI,provider);
 if(await contract.datasetRoot()!==c.datasetRoot||await contract.datasetDigest()!==c.datasetDigest)throw Error("Deployment commitment mismatch");
 return contract;
}
async function manifest(c){
 if(!manifestPromise)manifestPromise=(async()=>{
  const m=await json("./data/mint-manifest.json");if(!m||m.datasetRoot!==c.datasetRoot||m.datasetDigest!==c.datasetDigest||!Array.isArray(m.entries))throw Error("Manifest missing or incompatible");
  return new Map(m.entries.map(e=>[e.data.mapId,e]));
 })().catch(e=>{manifestPromise=null;throw e;});
 return manifestPromise;
}
async function status(value){const mapId=normalizeMapId(value),c=await config();if(!c)return {state:"pending"};const contract=await readContract(c);
 const tokenId=computeTokenId(mapId);
 if(await contract.isMinted(mapId))return {state:"minted",tokenId,owner:await contract.ownerOf(tokenId),url:EXPLORER[c.chainId]+"/token/"+c.address+"?a="+tokenId};
 const entry=(await manifest(c)).get(mapId);
 return {state:entry?"unminted":"unavailable",chainId:c.chainId};
}
async function mintProofOfFish(value){
 const mapId=normalizeMapId(value),c=await config();if(!c)throw Error("Contract not deployed");
 const reader=await readContract(c);if(await reader.isMinted(mapId))throw Error("Lake already minted");
 const entry=(await manifest(c)).get(mapId);if(!entry)throw Error("Lake not in committed manifest");
 const signer=await Wallet.getSigner(c.chainId),contract=new window.ethers.Contract(c.address,ABI,signer);
 // Validate calldata against the actual chain before requesting a signature.
 await contract.mint.staticCall(entry.data,entry.proof);
 const transaction=await contract.mint(entry.data,entry.proof); const receipt=await transaction.wait();
 if(receipt?.status!==1)throw Error("Mint transaction failed");
 return {tokenId:computeTokenId(mapId),txHash:transaction.hash};
}
export default {status,mintProofOfFish,normalizeMapId,computeTokenId};
