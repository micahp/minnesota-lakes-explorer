/* Browser wallet adapter; never handles or stores private keys. */
const listeners=new Map();let address=null,installed=false;
function notify(event,value){for(const f of listeners.get(event)||[])f(value);}
function bind(){if(installed||!window.ethereum?.on)return;installed=true;
 window.ethereum.on("accountsChanged",a=>{address=a?.[0]||null;notify("accountsChanged",address);});
 window.ethereum.on("chainChanged",()=>notify("chainChanged",null));
 window.ethereum.on("disconnect",()=>{address=null;notify("disconnect",null);});
}
export default {
 async connect(){if(!window.ethereum)throw Error("No injected Ethereum wallet found"); const a=await window.ethereum.request({method:"eth_requestAccounts"});if(!a?.length)throw Error("No wallet account");address=a[0];bind();return address;},
 disconnect(){address=null;notify("disconnect",null);},
 isConnected(){return Boolean(address);}, getAddress(){return address;},
 on(event,f){if(!listeners.has(event))listeners.set(event,[]);listeners.get(event).push(f);},
 async getSigner(chainId){
  if(!address||!window.ethereum)throw Error("Connect your wallet first");
  const expected="0x"+chainId.toString(16); const current=await window.ethereum.request({method:"eth_chainId"});
  if(current.toLowerCase()!==expected)await window.ethereum.request({method:"wallet_switchEthereumChain",params:[{chainId:expected}]});
  const provider=new window.ethers.BrowserProvider(window.ethereum);
  if(Number((await provider.getNetwork()).chainId)!==chainId)throw Error("Wrong wallet network");
  const signer=await provider.getSigner(address);
  if((await signer.getAddress()).toLowerCase()!==address.toLowerCase())throw Error("Wallet account changed");
  return signer;
 }
};
