## Task 1: How your null result fits the literature

Your study is best framed as a **micro-mechanism test** inside the larger algorithmic-harm debate. The major platform studies ask whether changing ranking systems changes exposure, engagement, or attitudes. For example, Guess et al. randomized Facebook and Instagram users into reverse-chronological feeds and found large changes in platform use and content exposure, including more political and untrustworthy content, less uncivil/slur content on Facebook, and no detectable change in polarization or political knowledge over the study period. ([Andrew (Andy) Guess][1]) Milli et al. ask a more mechanism-focused question: relative to a reverse-chronological baseline, does an engagement-based Twitter/X ranking system amplify emotional, partisan, and out-group-hostile content, and does that align with what users say they want? Their answer is largely “yes” for amplification and “not fully” for stated preference, especially for political tweets.  González-Bailón et al. add another important decomposition: potential exposure, algorithmically curated exposure, and engagement are distinct stages, and ideological segregation increases as one moves from what users could see, to what they actually see, to what they engage with. ([gsb.stanford.edu][2])

Your design isolates a narrower link in that causal chain: **holding the content inventory fixed, does Facebook’s original order causally change how attention decays over feed position?** That is different from asking whether the Facebook algorithm changes the set of posts users see. Because both conditions use the same first 50 posts originally captured from Facebook, even the “randomized” feed is not a random draw from the user’s full possible inventory; it is a random reshuffling of an already algorithmically selected top-50 set. So the study is not “algorithmic feed versus uncurated feed.” It is closer to a **position-bias and attention-allocation experiment**.

The null result therefore rules out one simple mechanism: that Facebook’s original sorting, by itself, changes the **rate** at which dwell time falls across successive positions in a re-displayed feed. It does **not** rule out algorithmic amplification through content selection, session initiation, notification timing, creator incentives, or biased learning from engagement signals.

A plausible mechanism for the null is that **attention decay is primarily an interface/session-state phenomenon, not an ordering phenomenon**. Once users enter a scrolling mode, they may apply a stable scanning policy: glance, triage, dwell briefly on personally salient items, then continue until fatigue, boredom, or opportunity cost ends the session. Infinite-scroll work describes social media use as a loop that can elongate sessions and feel difficult to break, while viewport-time work shows that viewport measures can capture aspects of attention but are not identical to eye-tracked cognitive attention. ([uni-ulm.de][3]) ([s.tech.cornell.edu][4]) In that world, the algorithm may affect **which** posts receive early exposure and how often users return, while the within-session exponential decay parameter (\lambda) remains similar across original and randomized orders.

Several other mechanisms could also produce the null:

1. **Selection already happened before your manipulation.** Facebook’s algorithm may have already filtered thousands of possible posts down to the first 50. Randomizing within that high-ranked set removes rank order but not algorithmic inventory selection.

2. **Original rank may optimize total engagement, not decay slope.** A feed could increase total session time, return probability, reactions, or comments without changing the linear or exponential slope of dwell time over position. A null on (\lambda) could coexist with differences in intercept, total dwell, scroll depth, stopping hazard, or engagement type.

3. **Post-level salience may dominate position.** Negative, political, visually rich, close-friend, or emotionally arousing posts may attract dwell wherever they appear. Pröllochs et al. show that negative words causally increase online news consumption in headline experiments, which suggests content features can overwhelm simple position effects. ([Nature][5])

4. **The live algorithm’s relevance signal may decay when posts are re-displayed.** A post that Facebook ranked highly at capture time may have depended on recency, current social context, notifications, comments, or novelty. Re-displaying it weeks later strips away some of the conditions that made the original order meaningful.

5. **Dwell time is a mixed signal.** It can reflect attention, confusion, idling, media length, reading difficulty, multitasking, or the fact that a video/image is physically present in the viewport. This matters because the broader literature increasingly distinguishes dwell, clicks, likes, shares, and stated value as different behavioral signals rather than interchangeable measures of preference. ([arXiv][6])

6. **The harmful mechanism may be preference mismeasurement, not attentional decay.** Agan, Davenport, Ludwig, and Mullainathan argue that algorithms trained on automatic behaviors can mistake biased or impulsive actions for stable preferences; they find more algorithmic bias when the underlying behavior is more automatic. ([nber.org][7]) Your null is consistent with that view: the problem may not be that algorithmic order changes the slope of attention, but that platform features induce low-deliberation behavior that becomes training data.

The most useful interpretation is: **your study weakens the hypothesis that Facebook’s ranking order changes harm by mechanically altering attention-decay rates over a fixed feed. It redirects attention toward inventory selection, automaticity, engagement-label quality, session architecture, and content-level salience.**

## Other hypotheses your design can test

Your design has a strong advantage: because the same posts are shown under different orders, you can separate **post effects** from **position effects**. That opens several theoretically motivated hypotheses.

**Position bias.** Estimate the causal effect of moving the same post from position (p) to position (q) on dwell time, clicks, reactions, and recall. This is the cleanest use of the randomized order.

**Content resistance to decay.** Test whether negative, uncivil, political, out-group, untrustworthy, friend-authored, group-authored, video, image, or link posts decay more slowly than neutral/social posts. The question becomes not “does attention decay?” but “which content types escape decay?”

**Algorithmic front-loading.** Test whether Facebook’s original order places attention-grabbing posts earlier than random order. Even if the overall slope is unchanged, original order may increase early-session dwell or the probability that users continue past the first few posts.

**Revealed versus stated preference.** After exposure, ask whether users wanted to see each post, found it valuable, regretted spending time on it, or would ask to see less like it. Then compare original rank and dwell time against stated value. This directly connects your design to the Milli et al. and Agan et al. preference-mismeasurement arguments.  ([nber.org][7])

**Automaticity as a moderator.** Use scrolling speed, inter-scroll intervals, session duration, time of day, self-reported goal, or cognitive load as indicators of automatic use. The hypothesis would be: dwell and engagement align less well with stated preference during faster, more habitual sessions.

**Emotional spillovers.** Test whether an uncivil, negative, or out-group-hostile post affects dwell on the next few posts. Harm may operate through affective carryover rather than through the position slope itself.

**Stopping hazard.** Instead of only modeling dwell over the first 50 positions, model the probability of leaving the feed after each post. Original order may not change (\lambda), but it may delay abandonment.

**Source ecology.** Compare friends, groups, pages, news sources, recommended posts, and reshared posts. Reshares are especially relevant because Facebook experiments found that removing reshared content reduced exposure to political news, untrustworthy content, clicks, reactions, and partisan news clicks, while not detectably shifting beliefs or opinions. ([gsb.stanford.edu][8])

**Learning-data bias.** Use the randomized order to train a position-debiased model of what users dwell on, then compare it to a model trained on original-order dwell. If the original-order model overpredicts interest in negative or uncivil content, that would show how ranking and attention data jointly create biased training labels.

Analytically, I would avoid relying only on per-session slopes. A stronger specification would use item-level models with user and post fixed effects, flexible nonlinear position terms, and interactions:

[
\log(1+\text{dwell}*{uip}) =
\alpha_u + \gamma_i + f(p) + \beta \cdot \text{OriginalOrder}*{us}

* \delta \cdot f(p)\times \text{OriginalOrder}_{us}
* \theta \cdot \text{ContentType}*i \times f(p) + \epsilon*{uip}.
  ]

Then separately model session stopping with a survival/hazard model. This would let you distinguish decay, capture, content salience, and abandonment.

## Task 2: Future studies to bridge the competing findings

The cleanest synthesis is that social media harm is not produced by “the algorithm” alone or by “user preferences” alone. It emerges from a loop:

[
\text{Interface} \rightarrow \text{User state} \rightarrow \text{Behavioral signal} \rightarrow \text{Ranking model} \rightarrow \text{Exposure} \rightarrow \text{Future behavior and content supply}.
]

The unresolved question is where in that loop the harmful distortion enters.

The literature points to several candidate mechanisms. Engagement incentives favor some content types: out-group language is a strong predictor of social media engagement, and moral-emotional language has been shown to increase diffusion in political networks. ([PNAS][9]) ([PNAS][10]) Ranking audits show that platform algorithms can amplify political or emotional content relative to chronological baselines. ([PNAS][11])  But the large Meta election studies also show that changing feeds can strongly change exposure and activity without producing short-run shifts in measured attitudes, and reducing like-minded-source exposure decreased uncivil and misinformation-repeat-offender content while still producing no measurable attitudinal effects. ([Andrew (Andy) Guess][1]) ([Nature][12]) That pattern suggests that future work needs sharper mechanism measures, not just final-outcome measures like polarization.

Here are the most promising future-study designs.

### 1. Cross ranking systems with interface features

Run a factorial experiment:

[
\text{Ranking objective} \times \text{Interface design}
]

Ranking arms could include original engagement-based ranking, reverse chronological, random, stated-preference ranking, and “civic-quality” ranking. Interface arms could include infinite scroll, paginated feed, stop cues, autoplay on/off, visible like counts on/off, and notification batching.

The key hypothesis is an interaction: engagement-based ranking may amplify harmful content most strongly when the interface induces automatic, low-friction behavior. If algorithmic effects shrink under pagination, stop cues, or slower interaction, then the culprit is not ranking alone but ranking under automaticity.

### 2. Measure preference error directly

For each post, collect multiple signals: dwell, click, reaction, share, immediate stated value, delayed stated value, regret, perceived usefulness, and “show me less/more like this.” Then estimate when engagement diverges from reflective preference.

This study would directly test the revealed-versus-actual-preference mechanism. Milli et al. already show that political tweets selected by the engagement-based timeline can be less preferred than reverse-chronological political tweets, while stated-preference ranking reduces some negative and hostile content but may also reinforce pro-attitudinal exposure.  The next step is to ask when that divergence is largest: fast scrolling, fatigue, boredom, emotional arousal, notifications, or social comparison contexts.

### 3. Decompose inventory, ranking, exposure, and engagement

Use a browser panel or platform collaboration to capture four layers for the same user:

1. Posts the user could have seen.
2. Posts the algorithm ranked into the feed.
3. Posts actually visible in the viewport.
4. Posts engaged with.

This extends the González-Bailón framework from aggregate exposure to individual-level causal estimation. The goal is to quantify how much ideological segregation, negativity, or low-quality exposure comes from follow choices, algorithmic ranking, position bias, and user engagement. ([gsb.stanford.edu][2])

### 4. Study notifications as session initiators

The feed is only part of the system. Push notifications may pull users into sessions when they are bored, tired, lonely, or cognitively depleted. Recent state lawsuits against Meta allege that features such as algorithmic design, frequent alerts, and infinite scrolling were used to increase youth engagement; legally those remain allegations, but scientifically they point to session initiation as a mechanism worth isolating. ([Colorado Attorney General][13])

A future study could randomize notification frequency, timing, and emotional framing, then measure whether notification-triggered sessions are more automatic, more regretful, more negative, or less aligned with stated goals than self-initiated sessions.

### 5. Study supply-side incentives

A major missing link is content production. Algorithms do not merely select from a fixed pool; they teach creators what works. If creators learn that outrage, negativity, or partisan hostility gets ranked and monetized, the future inventory becomes more harmful even if the ranking algorithm was not explicitly designed to promote harm.

One study could recruit creators into a controlled platform and randomize the feedback they receive: engagement-maximizing analytics versus quality-weighted analytics versus stated-audience-value analytics. The outcome would be whether creators produce more negative, moralized, hostile, or misleading content under different incentive systems.

### 6. Combine content-level RCTs with feed-level RCTs

Pröllochs et al. show that negative wording can causally increase news consumption. ([Nature][5]) Feed studies show that ranking changes exposure. The bridge is to randomize both content features and feed position: same story, multiple headlines; same source, different emotional tone; same claim, civil versus uncivil framing; same political issue, in-group versus out-group target.

Then measure not only clicks and dwell, but memory, belief accuracy, out-group affect, perceived importance, regret, and later sharing. This would connect attention capture to downstream harm.

### 7. Use longitudinal closed-loop recommenders

A one-shot feed experiment cannot test feedback loops. A better mechanism test is a multi-week synthetic or semi-real platform where users’ behavior actually trains the next day’s recommendations. Randomize whether the model learns from clicks/dwell, stated preferences, wellbeing ratings, or civic-quality labels.

This directly tests whether automatic engagement causes the recommender to drift toward negative or divisive content over time.

### 8. Separate immediate affect from durable attitudes

A recurring pattern is that feed interventions change exposure and engagement more readily than they change polarization or political beliefs. One possibility is that attitudes are too sticky or the interventions too short. Another is that the harm is not primarily ideological conversion; it may be anger, social distrust, compulsive use, distorted salience, anxiety, or misperceived public opinion.

Future studies should measure intermediate mediators repeatedly: anger, anxiety, perceived out-group hostility, perceived norm extremity, social comparison, regret, sleep displacement, and perceived control. These may be more sensitive than endline polarization scales.

## The most direct next study building on yours

The strongest extension of your design would be:

[
\text{Original vs randomized order} \times \text{infinite scroll vs paginated/stop-cue interface}
]

For each post, collect dwell, click, reaction, recall, stated value, regret, and “show me more/less like this.” Also classify content for negativity, incivility, politicalness, source type, trustworthiness, and out-group hostility.

The decisive test would be whether harmful-content attention and revealed/stated preference divergence appear mainly under **original ranking plus automatic-scroll interface**. If yes, that supports your synthesis: the algorithm is not intrinsically harmful in isolation, but platform features create behavioral signals that make engagement optimization misread users and amplify content they do not reflectively endorse.

[1]: https://andyguess.com/publication/doi-10-1126-science-abp-9364/ "How do social media feed algorithms affect attitudes and behavior in an election campaign? | Andrew (Andy) Guess"
[2]: https://www.gsb.stanford.edu/faculty-research/publications/asymmetric-ideological-segregation-exposure-political-news-facebook?utm_source=chatgpt.com "Asymmetric Ideological Segregation in Exposure to Political News on ..."
[3]: https://www.uni-ulm.de/fileadmin/website_uni_ulm/iui.inst.100/1-hci/hci-paper/2023/4-TheLoopAndHowToBreakIT.pdf "The Loop and Reasons to Break It: Investigating Infinite Scrolling Behaviour in Social Media Applications and Reasons to Stop"
[4]: https://s.tech.cornell.edu/assets/papers/viewport-time-chi2017.pdf "Modeling Sub-Document Attention Using Viewport Time"
[5]: https://www.nature.com/articles/s41562-023-01538-4 "Negativity drives online news consumption | Nature Human Behaviour"
[6]: https://arxiv.org/abs/2209.10464 "[2209.10464] Quantifying attention via dwell time and engagement in a social media browsing environment"
[7]: https://www.nber.org/papers/w30981 "Automating Automaticity: How the Context of Human Choice Affects the Extent of Algorithmic Bias | NBER"
[8]: https://www.gsb.stanford.edu/faculty-research/publications/reshares-social-media-amplify-political-news-do-not-detectably-affect?utm_source=chatgpt.com "Reshares on Social Media Amplify Political News but Do Not Detectably ..."
[9]: https://www.pnas.org/doi/pdf/10.1073/pnas.2024292118?utm_source=chatgpt.com "Out-group animosity drives engagement on social media - PNAS"
[10]: https://www.pnas.org/doi/pdf/10.1073/pnas.1618923114?utm_source=chatgpt.com "Emotion shapes the diffusion of moralized content in social networks - PNAS"
[11]: https://www.pnas.org/doi/pdf/10.1073/pnas.2025334119?utm_source=chatgpt.com "Algorithmic amplification of politics on Twitter - PNAS"
[12]: https://www.nature.com/articles/s41586-023-06297-w "Like-minded sources on Facebook are prevalent but not polarizing | Nature"
[13]: https://coag.gov/press-releases/bipartisan-coalition-of-attorneys-general-file-lawsuits-against-meta-for-harming-youth-mental-health-through-its-social-media-platforms/?utm_source=chatgpt.com "Bipartisan coalition of attorneys general file lawsuits against Meta ..."
