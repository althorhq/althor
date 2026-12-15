# Althor bio

## X bio (160 characters max)
Settlement desks for tokenized US stocks on Robinhood Chain. Trade when NYSE sleeps, settle on the opening print.

## X bio, alternative
The night shift for tokenized stocks. Four settlement desks live on Robinhood Chain mainnet.

## Name / handle
Name: Althor
Handle ideas: @althorhq, @althorxyz, @althor_desk

## Pinned post / short description
NYSE trades 32.5 hours a week. Tokenized stocks trade all 168.

Althor settles the hours in between: four desks on Robinhood Chain that price a stock while the exchange is closed and settle against the real opening print.

Weekend Swap: sell on Saturday, settle on Monday's open
Recall Relay: a loan recall moves the loan, not your short
Freeze Lending: freeze and hedge at 2 a.m., sell after the open
Lien Margin: borrow against shares without selling them

Live on Robinhood Chain mainnet for TSLA. Not audited.

## GitHub org description (one line)
Settlement desks for tokenized US stocks on Robinhood Chain: weekend trades, loan recalls, frozen liquidations, lien margin.

## Long description (website / listings)
Althor is a settlement engine for tokenized US stocks on Robinhood Chain. Tokens move every hour of the week, but NYSE is open
for only 32.5 of them. Althor's four desks handle what breaks in the gap. A share can be sold on Saturday at the perp mark and
settled against Monday's opening print. A recalled loan is auctioned to a standby lender instead of forcing a buy-in. A loan that
goes under water at night freezes behind a perp hedge and is sold after the open. And shares can back a margin account without
leaving the holder's wallet.

Prices come from the xyz:TSLA perp mark while the market is closed and from a bonded opening-print report at the open, open to
challenge for 30 minutes. The desks are deployed on Robinhood Chain mainnet for Tesla and support any official Robinhood stock
token. The contracts are not audited. Nothing here is investment advice.

## Facts to keep straight
- US stocks and ETFs only. Crypto is not a settled asset (it trades 24/7); USDG pays loans and margin.
- Mainnet: TSLA, all four desks. Freeze Lending's hedge perp and Lien Margin's perp leg are still mocks.
- The deployer posts marks and opening prints and arbitrates challenges.
