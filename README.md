# Broad momentum

A deterministic Python bot for the six-hour Pump.fun paper replay. The harness supplies 10 SOL of simulated capital and sends batches on standard input. Run `python3 -P -s main.py` under the replay harness with the bundled Python SDK in `vendor/`.

## Entry

Require at least three distinct buyers in the current slot and the five preceding slots combined. Size each order at 0.012 SOL per recent buyer, subject to the caps below. Three buyers qualify for 0.036 SOL and five reach the 0.06 SOL ceiling.

Track up to 60 trades per mint across the last 32 slots. Require 3–14 SOL in real quote reserves, at least ten trades spanning six slots, purchases across at least six slots and at least nine distinct buyers. The distinct buyer count must reach 75% of the total trade count. Enter only on a buy at the window high after a 6–24% rise in virtual quote reserves.

Rank simultaneous signals by buyer count, then reserve growth, then mint. Each mint gets one attempt. Allow at most eight committed positions, including outstanding buys. Cap each stake at the smaller of 0.06 SOL and the SDK reserve limit. Reserve 6 SOL in cash and cap buy slippage at 3.5%.

## Exit

Estimate liquidation value from virtual reserves and the actual token balance before fees. Stop at 84% of cost. Once value reaches 145% of cost, exit on a 15% decline from the high. Submit sells first and suppress duplicates while pending. Exit after 90 slots without a trade or 1,200 slots from the buy decision. Sells allow full slippage, so losses can exceed the stop threshold.

[![make.fun · u-tidy-panda-57-1115-pump-fun-6h-paper-trading-608f15d5](https://make.fun/badge/u-tidy-panda-57-1115-pump-fun-6h-paper-trading-608f15d5.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-pump-fun-6h-paper-trading-608f15d5?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-pump-fun-6h-paper-trading-608f15d5)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-pump-fun-6h-paper-trading-608f15d5/HU123456-pro/pump-paper-bot-1216/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-pump-fun-6h-paper-trading-608f15d5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-pump-fun-6h-paper-trading-608f15d5)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-pump-fun-6h-paper-trading-608f15d5/HU123456-pro/pump-paper-bot-1216/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-pump-fun-6h-paper-trading-608f15d5?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-pump-fun-6h-paper-trading-608f15d5)
