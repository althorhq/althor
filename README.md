# Althor

Settlement desks for tokenized US stocks on Robinhood Chain:
four contracts that handle what breaks while NYSE is closed.

| Desk | What it does |
|---|---|
| Weekend Swap | Sell on Saturday at the perp mark; correction margin settles against Monday's opening print |
| Recall Relay | A lender recall moves the loan to a standby lender by auction; no buy-in |
| Freeze Lending | Under water while closed: freeze + perp hedge, Dutch auction after the open |
| Lien Margin | Lock shares in LienBox, trade on Elysium against the credit |

## On Robinhood Chain mainnet

All four desks are deployed on Robinhood Chain mainnet (chain id 4663) for Tesla, wired to the official Robinhood TSLA token
and USDG (Global Dollar, 6 decimals; prices are posted in USDG base units per share). NYSE calendar loaded through 2027-03-12. Opening-print bond: 10 USDG (the first pair with a 100 USDG bond, 0x7517a12EdD02d9F31FCCE220290166127E4d11c4 / 0x12819d5AadBF593b00C4ad3Cbe52b843DfEE5355, is superseded and unused).
Deploy: `cd engine && npx hardhat run scripts/mainnet.cjs --network rhmain` (key: `~/.althor-mainnet/deployer.key`), record: `engine/data/mainnet.json`.

Perp legs: Freeze Lending hedges in MockPerp and Lien Margin keeps positions in MarginEngine. Both are working on-chain vaults on
Robinhood Chain, settled in USDG and priced by live Hyperliquid marks (xyz:TSLA, HYPE); they are not Hyperliquid itself and need
USDG liquidity from the owner. HYPEPERP is only the price key for HYPE. The deployer posts marks and opening prints and arbitrates
challenges. Not audited.

All 14 contracts are source-verified on the explorer (Blockscout, and Sourcify exact match).

| Contract | Address |
|---|---|
| TSLA (official Robinhood token) | [`0x322F0929c4625eD5bAd873c95208D54E1c003b2d`](https://robinhoodchain.blockscout.com/address/0x322F0929c4625eD5bAd873c95208D54E1c003b2d) |
| USDG (Global Dollar) | [`0x5fc5360D0400a0Fd4f2af552ADD042D716F1d168`](https://robinhoodchain.blockscout.com/address/0x5fc5360D0400a0Fd4f2af552ADD042D716F1d168) |
| MarkOracle | [`0xD002706cf61a77a63a82D425766D1f148eC504c5`](https://robinhoodchain.blockscout.com/address/0xD002706cf61a77a63a82D425766D1f148eC504c5) |
| FreezeMarkOracle | [`0x348b0526bC6FdDe94e732619bd6e35973114e4b4`](https://robinhoodchain.blockscout.com/address/0x348b0526bC6FdDe94e732619bd6e35973114e4b4) |
| NyseCalendar | [`0x42A227a16D989C31695017e94323839F2C10688A`](https://robinhoodchain.blockscout.com/address/0x42A227a16D989C31695017e94323839F2C10688A) |
| OpeningPrintOracle | [`0x70Bc99494E9C8dc3289f16C6C90e640AC5fE38dF`](https://robinhoodchain.blockscout.com/address/0x70Bc99494E9C8dc3289f16C6C90e640AC5fE38dF) |
| WeekendSwap | [`0x53A64319c3eD7EE59e227a432A1964D510964Ca9`](https://robinhoodchain.blockscout.com/address/0x53A64319c3eD7EE59e227a432A1964D510964Ca9) |
| RecallRelay | [`0x650aD93A23E4f126D8E478795feF1BFB0Ed65016`](https://robinhoodchain.blockscout.com/address/0x650aD93A23E4f126D8E478795feF1BFB0Ed65016) |
| FreezeLending | [`0xFBCb43Bc136DA4Fa2f114455049b9c6A64576117`](https://robinhoodchain.blockscout.com/address/0xFBCb43Bc136DA4Fa2f114455049b9c6A64576117) |
| MockPerp (on-chain perp vault for the Freeze hedge) | [`0x471E6467dB7006AC677efCa2c27dA3c553327739`](https://robinhoodchain.blockscout.com/address/0x471E6467dB7006AC677efCa2c27dA3c553327739) |
| FreezeVault | [`0xf14917886E2773e730363871E9cAfc4209C3F133`](https://robinhoodchain.blockscout.com/address/0xf14917886E2773e730363871E9cAfc4209C3F133) |
| RobinhoodInbox | [`0x81bcEA7FA6E67aEd9Caf14675A2ce3748Fa48E06`](https://robinhoodchain.blockscout.com/address/0x81bcEA7FA6E67aEd9Caf14675A2ce3748Fa48E06) |
| ElysiumInbox | [`0x713A6113B230F0A41d592680C25153FdB342F0Ba`](https://robinhoodchain.blockscout.com/address/0x713A6113B230F0A41d592680C25153FdB342F0Ba) |
| LienBox | [`0x45584F56069785E9Ce0FE2cE5ebFF3cF92c27760`](https://robinhoodchain.blockscout.com/address/0x45584F56069785E9Ce0FE2cE5ebFF3cF92c27760) |
| HYPEPERP (price key for the HYPE mark) | [`0xBe399E40F3e708748974e749b7096b52B35d797d`](https://robinhoodchain.blockscout.com/address/0xBe399E40F3e708748974e749b7096b52B35d797d) |
| MarginEngine | [`0x7702A351b733f620896AcB0A61dF4515f406161b`](https://robinhoodchain.blockscout.com/address/0x7702A351b733f620896AcB0A61dF4515f406161b) |

Supported stocks: any official Robinhood stock token (deployer `0x4783C67b63dE2B358Ac5951a7D41F47A38F3C046`, 100+ tokens).
The site shows 24 of them (`site/assets/stocks/list.tsv`; logos from financialmodelingprep.com).

## Layout
- `engine/` Hardhat project (contracts, 25 tests, backtest data). `npm ci && npx hardhat test`.
  Testnet key path: `~/.althor-testnet/deployer.key` (unused so far).
- `site/` the althor.org page: `build.py` writes `index.html` from the site template (kept out of this repo),
  `assets/` holds our own renders, logos, demo videos and `ca.js`, `demo-src/` renders the demo videos.
- `studio/` the owner panel at althor.org/studio: the CA in the top bar and manual buyback-and-burn.
- `brand/kit/` logo, X banner and bio.

## Content rules
Every number on the page comes from `engine/data/backtest.json`, `engine/data/demo.json` or the test run.



## Mark bot + keeper (runs on the VPS)
`engine/scripts/mark-bot.mjs`, installed as systemd service `althor-markbot` on the VPS (`/opt/althor/bot`, key in
`/opt/althor/secrets/deployer.key`, log `/opt/althor/bot/data/mark-bot.log`). Every 8 minutes it posts the xyz:TSLA perp mark
(Hyperliquid, 24/7) to MarkOracle and FreezeMarkOracle and the HYPE mark for Lien Margin, after checking TSLA against Yahoo
(skips if more than 8 % apart). As keeper it reports the TSLA opening print 2 minutes after each NYSE open (first 1-minute
candle, Yahoo), finalizes unchallenged prints after 30 minutes and settles Weekend Swap trades whose print is final.
Reporting a print needs a 10 USDG bond in the deployer wallet; it is refunded when the print is finalized. Cost: about 0.000002 ETH per cycle.
Update: `scp engine/scripts/mark-bot.mjs root@203.194.113.116:/opt/althor/bot/scripts/ && ssh root@203.194.113.116 systemctl restart althor-markbot`
