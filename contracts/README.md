# Proof of Fish v2

The old public mint accepted arbitrary metadata. This version requires an inclusion proof for an immutable publisher-committed historical DNR dataset. Anyone can collect a valid lake once; the contract charges no mint fee. It does not prove DNR endorsement or physical ownership.

## Generate and test from repo root

```sh
python -m pip install pandas xlrd
python scripts/test_lake_catalog.py
python scripts/build-lake-catalog.py
cd contracts
npm ci
npm test
node scripts/manifest.js ../data/lake-candidates.json ../data/mint-manifest.json
CANDIDATE_MANIFEST=../data/mint-manifest.json npm test
MINT_MANIFEST=../data/mint-manifest.json npm run deploy:local
```

Local deployments are temporary Hardhat chain 31337, not Base on-chain deployments. A candidate manifest is not authorized for mainnet. Read docs/mobile-foundation.md before promoting a candidate to reviewed. The actual manifest's root and digest must match the on-chain constructor commitments.

## External deployment (not executed)

Copy `.env.example` to a local ignored `.env` and configure a **new** signer securely. Use a small amount of Base Sepolia test ETH for validation. Do not use a historical/committed key. Run the following only after confirming the manifest and funding the desired chain:

```sh
MINT_MANIFEST=../data/mint-manifest.json DEPLOYMENT_OUTPUT=../data/proof-of-fish-deployment.json npm run deploy:base-sepolia
```

Verify the contract source with the two constructor parameters (datasetRoot and datasetDigest). Record the actual chain ID, address, transaction and block. Run the mint script against the verified deployment using `MINT_MANIFEST`, `DEPLOYMENT_CONFIG` and `LAKE_MAP_ID` on the same network. The browser reads `data/proof-of-fish-deployment.json` and `data/mint-manifest.json`; serve both only after verifying chain/address/commitments. A missing deployment config intentionally disables minting.

Mainnet adds the explicit `CONFIRM_BASE_MAINNET=YES` gate and requires provenance status `reviewed`. That status must reflect real independent review and source rights, not a flag changed to bypass the gate. Before mainnet, have external contract review, validate max-size record cost, review public mint/squatting tradeoffs and verify all testnet behavior including wallet switching. No production contract is deployed here.
