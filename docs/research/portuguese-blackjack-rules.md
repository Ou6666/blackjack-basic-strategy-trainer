# Portuguese / Casino Lisboa Blackjack rules

Research date: 2026-08-06

## Source hierarchy

1. **National regulation:** Portugal's SRIJ currently identifies [Portaria n.º 217/2007](https://www.srij.turismodeportugal.pt/sites/default/files/2022-06/Portaria_n_217_2007_regras_jogos_casinos.pdf) as the execution rules for casino Blackjack/21. The [SRIJ regulated-games page](https://www.srij.turismodeportugal.pt/pt/casinos-e-bingos/jogos-regulamentados) links this instrument and says the later Portaria n.º 401/2015 change adds poker-tournament rules, not Blackjack rules.
2. **Casino-specific publication:** [Casino Lisboa's Blackjack page](https://casino-lisboa.pt/pt/jogo/blackjack) describes how its game is played and confirms several operational details not explicit in the national text.

No secondary sources were used.

## Confirmed findings

### Initial deal, hole card, and reveal

- National rule 17 specifies the exact sequence: one face-up card to each active player in seat order; one face-up card to the dealer; then a second face-up card to each player; then a second dealer card face down. If the dealer's second card is accidentally exposed, it is discarded and replaced. ([Portaria 217/2007, rules 17-18, PDF pp. 7-8](https://www.srij.turismodeportugal.pt/sites/default/files/2022-06/Portaria_n_217_2007_regras_jogos_casinos.pdf))
- Casino Lisboa confirms that the dealer starts with one upcard and one face-down card, and expressly says the dealer turns the second card **after all players have decided**. If the upcard is an Ace or a ten-value card, play continues until the dealer's total is known. The publication does not describe an earlier peek/check step. ([Casino Lisboa, “Como jogar”](https://casino-lisboa.pt/pt/jogo/blackjack))

**Implementation-safe conclusion:** model an initially dealt dealer hole card that remains unknown while player decisions are made and is revealed after those decisions. Do not add a US-style pre-decision peek.

### Surrender

- The player may surrender only after the initial two cards have been dealt to both player and dealer, loses half the original stake, may not surrender against a dealer Ace, and cannot change the decision once made. This wording appears in both national rule 36 and Casino Lisboa's published rules. ([Portaria 217/2007, rule 36, PDF p. 8](https://www.srij.turismodeportugal.pt/sites/default/files/2022-06/Portaria_n_217_2007_regras_jogos_casinos.pdf); [Casino Lisboa, “Desistência”](https://casino-lisboa.pt/pt/jogo/blackjack))
- Casino Lisboa separately states that the hole card is revealed only after all players decide. Therefore surrender is offered while the dealer's second card is still unknown; the published rule does not state any dealer-Blackjack override of an accepted surrender. ([Casino Lisboa, “Como jogar” and “Desistência”](https://casino-lisboa.pt/pt/jogo/blackjack))

### Insurance

- Insurance is offered when the dealer upcard is an Ace, after all second cards have been dealt. The insurance stake may not exceed half the original stake. It wins twice its value if the dealer has Blackjack and is lost otherwise. National rule 33 and Casino Lisboa agree. ([Portaria 217/2007, rule 33, PDF p. 8](https://www.srij.turismodeportugal.pt/sites/default/files/2022-06/Portaria_n_217_2007_regras_jogos_casinos.pdf); [Casino Lisboa, “Seguro”](https://casino-lisboa.pt/pt/jogo/blackjack))

### Even money

- National rule 34 and Casino Lisboa both provide the equivalent of even money: a player with natural Blackjack facing a dealer Ace may elect to receive an amount equal to the original stake before the dealer's second card is known. ([Portaria 217/2007, rule 34, PDF p. 8](https://www.srij.turismodeportugal.pt/sites/default/files/2022-06/Portaria_n_217_2007_regras_jogos_casinos.pdf); [Casino Lisboa, “Como jogar”](https://casino-lisboa.pt/pt/jogo/blackjack))

### Splits, re-splits, split Aces, and DAS

- A pair is splittable when the two initial cards have the same value, even if their suits differ. Each resulting hand receives an equal stake and is played separately. ([Portaria 217/2007, rule 26, PDF p. 8](https://www.srij.turismodeportugal.pt/sites/default/files/2022-06/Portaria_n_217_2007_regras_jogos_casinos.pdf); [Casino Lisboa, “Divisão de pares”](https://casino-lisboa.pt/pt/jogo/blackjack))
- National rule 27 permits another split when a same-value card is received after the initial split. It supplies **no numeric maximum**. Casino Lisboa's public page does not discuss re-splitting. ([Portaria 217/2007, rule 27, PDF p. 8](https://www.srij.turismodeportugal.pt/sites/default/files/2022-06/Portaria_n_217_2007_regras_jogos_casinos.pdf))
- For split Aces, only one additional card is dealt to each Ace. An Ace plus a ten-value card after a split is ordinary 21, not natural Blackjack. Both national and Casino Lisboa sources agree. ([Portaria 217/2007, rules 20 and 26, PDF p. 8](https://www.srij.turismodeportugal.pt/sites/default/files/2022-06/Portaria_n_217_2007_regras_jogos_casinos.pdf); [Casino Lisboa, “Divisão de pares”](https://casino-lisboa.pt/pt/jogo/blackjack))
- National rule 31 expressly permits Double After Split when the two-card split hand totals 9, 10, or 11. The player then receives exactly one card under the general double rule. Casino Lisboa's public page describes doubling initial two-card totals of 9/10/11 but does not separately mention DAS. ([Portaria 217/2007, rules 29 and 31, PDF p. 8](https://www.srij.turismodeportugal.pt/sites/default/files/2022-06/Portaria_n_217_2007_regras_jogos_casinos.pdf))

### Suited 6-7-8 and three 7s

- The qualifying hand must make 21 and be either 6-7-8 all in the same suit (Casino Lisboa adds that card order is irrelevant) or three 7s of any suits. ([Casino Lisboa, “Prémios especiais”](https://casino-lisboa.pt/pt/jogo/blackjack); [Portaria 217/2007, rule 35, PDF p. 8](https://www.srij.turismodeportugal.pt/sites/default/files/2022-06/Portaria_n_217_2007_regras_jogos_casinos.pdf))
- The special award equals three times the original stake and is paid immediately. It is additive: it does not replace any regular prize the hand may later earn when play continues. The controlling phrase is “sem prejuízo do prémio ... na continuação do jogo.” ([Casino Lisboa, “Prémios especiais”](https://casino-lisboa.pt/pt/jogo/blackjack))

**Implementation-safe settlement:** credit a separate special-award amount of `3 × original stake` as soon as the qualifying 21 is formed, then continue and settle the main hand normally. The sources call this three-times amount a *prize/award*; they do not describe it as merely returning the original stake.

## Still unresolved — do not infer

1. **Maximum re-splits / maximum hands:** national rules authorize repeated splitting but state no numeric cap; Casino Lisboa publishes no cap. Obtain direct written confirmation from Casino Lisboa or choose and document a product-level limit.
2. **Re-splitting Aces at Casino Lisboa:** the national re-split rule states no Ace exception, while the one-card-per-split-Ace restriction applies. Neither source explicitly explains the operational interaction, and Casino Lisboa does not publish an RSA rule. Do not claim RSA is enabled or disabled without a modelling decision or direct confirmation.
3. **Whether the special award applies to a 21 created after splitting:** neither source explicitly addresses this case. Do not assume inclusion or exclusion for Exact-EV mode.
4. **Precise action ordering among surrender, insurance/even money, split, and double:** the sources establish each action's eligibility window and that the hole card remains unknown, but do not publish a complete state-machine ordering for table prompts.

## Scope note

These findings apply to regulated Portuguese casino Blackjack and the currently published Casino Lisboa description. They do not verify table-specific limits, CSM mechanics, or unpublished house procedures.
