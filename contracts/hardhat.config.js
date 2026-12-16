require("@nomicfoundation/hardhat-toolbox");
require("dotenv").config();
const {subtask}=require("hardhat/config");
const {TASK_COMPILE_SOLIDITY_GET_SOLC_BUILD}=require("hardhat/builtin-tasks/task-names");
// Compile with the solc version pinned by package-lock rather than downloading it at build time.
subtask(TASK_COMPILE_SOLIDITY_GET_SOLC_BUILD).setAction(async (args, _hre, runSuper) => {
  if (args.solcVersion !== "0.8.26") return runSuper();
  const solc=require("solc");
  return {compilerPath:require.resolve("solc/soljson.js"),isSolcJs:true,version:"0.8.26",longVersion:solc.version()};
});
const accounts=process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [];
module.exports={
 solidity:{version:"0.8.26",settings:{optimizer:{enabled:true,runs:200},viaIR:true,evmVersion:"cancun"}},
 networks:{
  base:{url:process.env.BASE_RPC_URL || "https://mainnet.base.org",chainId:8453,accounts},
  baseSepolia:{url:process.env.BASE_SEPOLIA_RPC_URL || "https://sepolia.base.org",chainId:84532,accounts}
 },
 etherscan:{apiKey:process.env.BASESCAN_API_KEY || ""},
 paths:{sources:"./src",artifacts:"./artifacts",cache:"./cache"}
};
