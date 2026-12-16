import Wallet from "./wallet.js";
import ProofOfFish from "./proof-of-fish.js";
import lakeMap from "./map.js";
const walletBtn=document.getElementById("wallet-connect-btn"),walletAddress=document.getElementById("wallet-address-display"),container=document.getElementById("pof-section-container");
let selected=null,version=0,minting=false;
function display(text,url,allowMint=false){
 container.replaceChildren();
 const section=document.createElement("div");section.className="pof-section";
 const title=document.createElement("h3");title.textContent="Proof of Fish";section.append(title);
 const state=document.createElement("p");state.textContent=text;section.append(state);
 if(url){const a=document.createElement("a");a.href=url;a.textContent="View token on explorer";a.target="_blank";a.rel="noopener noreferrer";section.append(a);}
 if(allowMint){const b=document.createElement("button");b.id="mint-pof-btn";b.disabled=minting;b.textContent=minting?"Minting…":"Mint collectible";b.onclick=mint;section.append(b);}
 if(selected){const a=document.createElement("a");a.className="pof-fishing-link";a.href="./fishing-game/?lake="+encodeURIComponent(selected);a.textContent="Go virtual fishing";section.append(document.createElement("br"),a);}
 container.append(section);
}
function walletUI(){let a=Wallet.getAddress();walletBtn.textContent=a?a.slice(0,6)+"…"+a.slice(-4):"Connect Wallet";walletAddress.textContent=a?"Connected: "+a:"";}
async function refresh(){
 const id=selected,generation=++version;if(!id){container.replaceChildren();return;}
 display("Checking collection…");
 try {
  const s=await ProofOfFish.status(id);if(generation!==version)return;
  if(s.state==="pending")display("Not deployed. Minting is disabled.");
  else if(s.state==="minted")display("Collected · "+s.owner,s.url);
  else if(s.state==="unavailable")display("This lake is not included in the committed survey dataset.");
  else display(Wallet.isConnected()?"Available on chain "+s.chainId:"Connect a wallet to mint.",null,Wallet.isConnected());
 } catch(e){if(generation===version)display("Status unavailable: "+e.message);}
}
async function mint(){
 if(!selected||minting)return;
 const id=selected;minting=true;display("Confirm the transaction in your wallet.");
 try{await ProofOfFish.mintProofOfFish(id);await refresh();}
 catch(e){if(selected===id)display("Mint not completed: "+e.message,null,Wallet.isConnected());}
 finally{minting=false;await refresh();}
}
walletBtn.onclick=async()=>{try{if(Wallet.isConnected())Wallet.disconnect();else await Wallet.connect();}catch(e){walletAddress.textContent=e.message;return;}walletUI();refresh();};
for(const ev of ["accountsChanged","chainChanged","disconnect"])Wallet.on(ev,()=>{walletUI();refresh();});
lakeMap.onLakeSelected(lake=>{try{selected=ProofOfFish.normalizeMapId(lake.map_id);}catch(_){selected=null;}refresh();});
walletUI();
