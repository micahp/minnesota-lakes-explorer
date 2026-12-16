const fs=require("node:fs");
const {ethers}=require("ethers");
const TYPES=["string","string","string","string","uint256","string","string"];
const encoder=ethers.AbiCoder.defaultAbiCoder();
const text=(value,limit,label)=>{
 if(typeof value!=="string" || value!==value.trim() || !value || Buffer.byteLength(value,"utf8")>limit || /[\x00-\x1f\x7f]/.test(value) || /^unknown(?:\b|$)/i.test(value)) throw Error("Invalid "+label);
 return value;
};
function validDate(v){
 if(typeof v!=="string" || !/^\d{4}-\d{2}-\d{2}$/.test(v)) throw Error("Invalid date");
 const d=new Date(v+"T00:00:00Z"); if(Number.isNaN(d.valueOf())||d.toISOString().slice(0,10)!==v) throw Error("Invalid date");
 return v;
}
function normalizeMapId(v){
 if(typeof v!=="string" || !/^\d{6,8}$/.test(v)) throw Error("Invalid map ID");
 const id=v.padStart(8,"0");if(id==="00000000") throw Error("Invalid map ID");return id;
}
function normalizeLake(raw){
 const mapId=normalizeMapId(raw.mapId),name=text(raw.name,160,"name"),county=text(raw.county,120,"county");
 if(!Array.isArray(raw.species)||!raw.species.length||raw.species.length>200) throw Error("Invalid species");
 const species=raw.species.map(s=>text(s,120,"species")); if(new Set(species.map(s=>s.toLowerCase())).size!==species.length||species.some(s=>s.includes(","))) throw Error("Duplicate or ambiguous species");
 species.sort((a,b)=> a<b?-1:a>b?1:0);
 const speciesList=text(species.join(", "),4096,"species list"),firstSurveyDate=validDate(raw.firstSurveyDate),lastSurveyDate=validDate(raw.lastSurveyDate);
 if(firstSurveyDate>lastSurveyDate) throw Error("Reversed survey dates");
 return {mapId,name,county,speciesList,speciesCount:species.length,firstSurveyDate,lastSurveyDate};
}
const leaf=r=>ethers.keccak256(ethers.keccak256(encoder.encode(TYPES,[r.mapId,r.name,r.county,r.speciesList,r.speciesCount,r.firstSurveyDate,r.lastSurveyDate])));
function pair(a,b){return ethers.keccak256(ethers.concat(a.toLowerCase()<b.toLowerCase()?[a,b]:[b,a]));}
function makeTree(leaves){
 if(!leaves.length)throw Error("Empty dataset");
 const layers=[leaves];while(layers.at(-1).length>1){let row=layers.at(-1),next=[];for(let i=0;i<row.length;i+=2)next.push(i+1<row.length?pair(row[i],row[i+1]):row[i]);layers.push(next);}
 return {root:layers.at(-1)[0],proof:index=>{const p=[];for(let i=0;i<layers.length-1;i++){let sibling=index^1;if(sibling<layers[i].length)p.push(layers[i][sibling]);index=Math.floor(index/2);}return p;}};
}
function buildManifest(input){
 if(!input||input.schema!=="mlc-reviewed-lakes-v1"||!Array.isArray(input.lakes))throw Error("Expected reviewed lake input schema");
 const provenance=input.provenance;
 if(!provenance||!["fixture","candidate","reviewed"].includes(provenance.status)||!Array.isArray(provenance.sources)||!provenance.sources.length)throw Error("Missing provenance");
 const sources=provenance.sources.map(s=>({path:text(s.path,500,"source path"),sha256:text(s.sha256,64,"sha256")}));
 for(const s of sources)if(!/^[a-f0-9]{64}$/.test(s.sha256)||/^0+$/.test(s.sha256))throw Error("Invalid source digest");
 if(provenance.status==="reviewed"&&sources.some(s=>s.path.startsWith("fixture:")))throw Error("Fixture source cannot be marked reviewed");
 const review=text(provenance.review,1000,"review note");
 const lakes=input.lakes.map(normalizeLake).sort((a,b)=>a.mapId.localeCompare(b.mapId));
 if(new Set(lakes.map(x=>x.mapId)).size!==lakes.length)throw Error("Duplicate canonical map ID");
 const canonical={schema:"mlc-proof-of-fish-v2",provenance:{status:provenance.status,sources,review},lakes};
 const digest=ethers.keccak256(ethers.toUtf8Bytes(JSON.stringify(canonical)));
 const tree=makeTree(lakes.map(leaf));
 return {...canonical,datasetDigest:digest,datasetRoot:tree.root,entries:lakes.map((data,i)=>({data,proof:tree.proof(i)}))};
}
function verifyManifest(m){
 const input={schema:"mlc-reviewed-lakes-v1",provenance:m.provenance,lakes:m.lakes.map(r=>({mapId:r.mapId,name:r.name,county:r.county,species:r.speciesList.split(", "),firstSurveyDate:r.firstSurveyDate,lastSurveyDate:r.lastSurveyDate}))};
 const expected=buildManifest(input);
 if(JSON.stringify(expected)!==JSON.stringify(m)) throw Error("Manifest content, digest or proof mismatch");
 return expected;
}
if(require.main===module){
 const [input,output]=process.argv.slice(2);
 if(!input||!output)throw Error("Usage: node scripts/manifest.js reviewed-lakes.json mint-manifest.json");
 const m=buildManifest(JSON.parse(fs.readFileSync(input,"utf8")));fs.writeFileSync(output,JSON.stringify(m,null,2)+"\n");
 console.log("Dataset:",m.datasetRoot,"records:",m.entries.length,"status:",m.provenance.status);
}
module.exports={normalizeLake,normalizeMapId,leaf,makeTree,buildManifest,verifyManifest};
