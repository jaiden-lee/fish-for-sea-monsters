# Monetization plan

Last updated: December 30, 2026

**Everything here is proposed.** Kai asked for ideas on December 30, 2026. Nothing is built or agreed, and all prices are first guesses. What the team has already said is under "Making money" in [`GAME_DESIGN.md`](GAME_DESIGN.md).

## The idea

Free taste, then a small first purchase, then a few bigger ones. Every offer is easy to see, says exactly what you get, and is as good a deal as it claims.

## What to sell

Robux prices. "Odds" means the item changes catch chances, directly or through better rods. See [Rules](#rules-from-roblox).

| Step | Offer | Price | Odds | Kind |
| --- | --- | --- | --- | --- |
| Free | Try 2x Training for one session (Roblox's free trial) | 0 | A little, through depth | Pass trial |
| First | One x2 Training boost, 30 minutes | 25 | A little | Product |
| First | **Starter Pack:** Goldfish bobber and 3 boosts | 49, instead of 154 | A little | Product, once per player |
| Middle | Bobber or cast trail | 79 | No | Pass |
| Middle | 2x Training forever | 149 | A little | Pass |
| Middle | 2x Doubloons forever | 199 | Yes, through rods | Pass |
| Middle | Pond theme, such as lava or candy | 199 | No | Pass |
| Big | **Captain's Bundle:** both 2x passes, a pond theme, all shop bobbers of that time, gold name | 799 | Yes | Product |
| Big | Event creature, sold directly and never random | 399 | No | Product |

- The Starter Pack saving is real: the bobber is 79 alone and three boosts are 75.
- Goldfish and other shop bobbers replace the look of the rod's own bobber. They keep the `Lure` tip.
- A private server is also worth selling, for friends who want to play together.

## Psychology, and how we use it

| Idea | What the research says | In our game |
| --- | --- | --- |
| Foot in the door | A small yes makes a bigger yes a bit likelier. The effect is small: r = .09 to .17 in [one review](https://www.slideshare.net/slideshow/burger/2497673), .17 in [another](https://pure.psu.edu/en/publications/sequentialrequest-persuasive-strategies-metaanalysis-of-footinthe/) | Free trial, then 25 or 49, then 149. The small item has to be good, or there is no second purchase |
| Starter offers | In one [Kongregate game](https://blog.kongregate.com/new-buyer-packs), buyers went from 0.68% to 0.9% of players, and 74% of pack buyers bought again. The dearer pack did better in its test | One Starter Pack. Test 49 against 99 instead of guessing |
| Sunk cost, the fair way | People stay with what they have put effort or money into | **What you own counts:** the Captain's Bundle gets cheaper for every part you already have |
| Endowed progress | People given a head start [finish more often](https://ideas.repec.org/a/oup/jconrs/v32y2006i4p504-512.html) | Bobber collection bar that starts with the rod bobbers you already earned |
| Scarcity | A real end date helps people decide. Google suggests [3 to 5 days](https://android-developers.googleblog.com/2016/08/5-tips-to-help-you-improve-game-as-a-service-monetization.html) for a starter offer | Starter Pack for 3 days after the tutorial, and one Weekly Deal |
| Anchoring | A big price makes a middle one look small | Captain's Bundle first in the shop, 2x passes right below it |
| Showing off | Others see what you bought | Bobbers, trails, ponds and names, visible to the whole server |

## Limited-time deals

- **Starter Pack:** 3 real days from the end of the tutorial, once per player. After that it's gone for good.
- **Weekly Deal:** one cosmetic at 40% off, the same for everyone, changing every Monday.
- **Weather and holidays:** an event creature or bobber, on sale only during the event. Say if it may come back.
- A timer always ends for real. An old price is always one that people could really pay.

## Where players see it

1. **Shop button:** the red one on the left, now "Soon!". A small "DEAL" tag shows while there's an unseen offer.
2. **Offer card:** at the right of the screen, with picture, price, real time left and Details, like the Lucky Snipe card in Snipe For Animals. One at a time. It folds into a small icon when closed.
3. **At the right moment:** 2x Training on the training screen, 2x Doubloons on the Welcome Back message, bobbers in the rod shop.
4. **In the world:** a stand at the Market with the week's bobber in 3D.

- Never during fishing, a reveal or the tutorial. At most one card opens by itself in a session.
- Details opens the shop. Only the button with the price opens Roblox's purchase window.

Shop order: this week's deal, Captain's Bundle, passes, bobbers and trails, pond themes, boosts.

## What we leave out

Many of our players are children, so these cost more trust than they earn:

- Timers that restart, invented old prices, or "3 left" without a real count.
- "Don't waste what you spent", or offers right after a bad catch.
- Things that get lost unless you pay.
- Paid eggs or wheels at launch.

This is also a real risk. Epic paid [$245 million](https://www.ftc.gov/node/80648) over tricky purchases in Fortnite, and the maker of Genshin Impact [$20 million](https://www.ftc.gov/node/87282), partly over loot boxes and children. A [University of Sydney study](https://www.sydney.edu.au/news-opinion/news/2026/05/17/inside-the-pay-to-play-world-of-roblox-targeting-children-.html) from May 2026 found misleading purchases in 14 of 15 Roblox games, and names countdown timers.

## Rules from Roblox

Checked on December 30, 2026: [paid random items](https://create.roblox.com/docs/production/monetization/paid-random-items), [passes](https://create.roblox.com/docs/production/monetization/passes), [managed pricing](https://create.roblox.com/docs/production/monetization/managed-pricing) and [video ads](https://create.roblox.com/docs/production/promotion/rewarded-video-ads).

- **Odds:** anything paid that changes the odds must explain it in numbers before the purchase, and the shown odds must update. Roblox names a "magic fishing rod" as an example. So we need an **Odds panel** with the player's true chances, adding up to 100%.
- **Some players may not get paid random items.** Check `ArePaidRandomItemsRestricted` for each player, on the server too. They always get the cosmetics.
- **Not clear yet:** whether 2x Training and 2x Doubloons count, because they only change odds indirectly. Ask Roblox. Until then, hide them, the boosts and both bundles from restricted players.
- **Prices differ per player.** New items join managed pricing by default, and regional prices can be 30% to 100% of ours. Work out "% off" from the live prices, or take deal items out of it.
- **Free trials:** never save what a trial gives, and check `GetPassOwnershipAsync().Owned` before anything permanent.
- **Video ads:** need about 2,000 visitors a month, and the reward can't be random. A free x2 boost fits.
- Roblox also pays 5 Robux a day for each active spender who plays for 10 minutes, if we're among their first three games that day. So a fun game earns without a sale.

## Order to build

1. Odds panel, open to everyone.
2. Shop with 2x Training, its free trial and three bobbers.
3. Starter Pack and the offer card.
4. 2x Doubloons, Captain's Bundle and Weekly Deal.
5. Later, if people buy: pond themes, event creatures, video ads, season pass.

**Not at launch:** doubloons for Robux, because they buy rods. Also Lucky Casts like in Snipe For Animals, which are clearly paid random items.

**What to measure:** the share of players who buy, how many buy again, and how many come back the next day. If an offer raises sales but fewer players come back, take it out.

## To decide

- [ ] Are the 2x passes fine, or should we only sell looks?
- [ ] Prices, with Allison.
- [ ] May an event creature earn doubloons, or is it only for looks?
